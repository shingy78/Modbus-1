"""Mini-usine simulée : un automate Modbus commande un convoyeur.

Lancement : python3 usine.py
Les étudiants n'ont pas besoin de lire ni de modifier ce fichier.

    écran opérateur ──┐
    supervision ──────┼── réseau ── automate ── convoyeur
    poste inconnu ────┘
      (modbus.py)

Les équipements échangent de vrais messages Modbus TCP, mais uniquement à
l'intérieur de cet ordinateur. L'écran opérateur demande un code. L'automate,
lui, n'en demande pas : Modbus ne prévoit ni code ni identité.
"""
import configparser
import json
import socketserver
import struct
import threading
import time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import modbus
from modbus import MARCHE, PIECES_BONNES, PIECES_TOMBEES, VITESSE

DOSSIER = Path(__file__).parent
PORT_PAGE = 8000

ECRAN = "192.168.1.20"
SUPERVISION = "192.168.1.30"

VITESSE_MAX_SURE = 6     # Au-delà, des pièces tombent du convoyeur.
PART_PIECES_TOMBEES = 0.8


def lire_reglages():
    """Renvoie (vitesse, code). Arrête le programme si le fichier est incorrect."""
    config = configparser.ConfigParser(interpolation=None)
    try:
        config.read_string((DOSSIER / "reglages.ini").read_text(encoding="utf-8"))
        vitesse = int(config["convoyeur"]["vitesse"])
        code = config["convoyeur"]["code_operateur"].strip()
        if not 1 <= vitesse <= 10:
            raise ValueError
    except (OSError, KeyError, ValueError, configparser.Error):
        raise SystemExit(
            "Le fichier reglages.ini contient une erreur. Vérifiez les lignes "
            "vitesse (nombre entier de 1 à 10) et code_operateur."
        ) from None
    return vitesse, code


# --- Journal ----------------------------------------------------------------

class Journal:
    """Garde les derniers ordres : quand, qui, quoi, et avec quel résultat."""

    def __init__(self):
        self.lignes = deque(maxlen=12)

    def noter(self, source, ordre, resultat):
        heure = time.strftime("%H:%M:%S")
        self.lignes.appendleft(
            {"heure": heure, "de": source, "ordre": ordre, "resultat": resultat}
        )
        print(f"{heure}  {source}  ordre={ordre}  resultat={resultat}", flush=True)


journal = Journal()


def nommer_ordre(registre, valeur):
    if registre == MARCHE and valeur in (0, 1):
        return "DEMARRER" if valeur else "ARRETER"
    if registre == VITESSE:
        return f"VITESSE={valeur}"
    return f"REGISTRE_{registre}={valeur}"


# --- Automate et convoyeur --------------------------------------------------

class Convoyeur:
    """Le convoyeur transporte « vitesse » pièces toutes les 10 secondes."""

    def __init__(self, vitesse):
        self.verrou = threading.Lock()
        self.en_marche = True
        self.vitesse = vitesse
        self.bonnes = 0.0
        self.tombees = 0.0
        self.dernier_calcul = time.monotonic()

    def _actualiser(self):
        maintenant = time.monotonic()
        if self.en_marche:
            pieces = (maintenant - self.dernier_calcul) * self.vitesse / 10
            part = PART_PIECES_TOMBEES if self.vitesse > VITESSE_MAX_SURE else 0
            self.tombees += pieces * part
            self.bonnes += pieces * (1 - part)
        self.dernier_calcul = maintenant

    def registres(self):
        with self.verrou:
            self._actualiser()
            return {
                MARCHE: int(self.en_marche),
                VITESSE: self.vitesse,
                PIECES_BONNES: int(self.bonnes) % 65536,
                PIECES_TOMBEES: int(self.tombees) % 65536,
            }

    def ecrire(self, registre, valeur):
        """Renvoie 0 si l'ordre est exécuté, sinon le numéro d'erreur Modbus."""
        with self.verrou:
            self._actualiser()
            if registre == MARCHE:
                if valeur not in (0, 1):
                    return 3
                self.en_marche = bool(valeur)
            elif registre == VITESSE:
                if not 1 <= valeur <= 10:
                    return 3
                self.vitesse = valeur
            else:
                return 2
            return 0


class Automate(socketserver.BaseRequestHandler):
    """Répond aux messages Modbus, sans demander qui les envoie."""

    convoyeur = None

    def handle(self):
        self.request.settimeout(10)
        source = modbus.adresse_usine(self.client_address[0])
        try:
            while True:
                numero, unite, demande = modbus.recevoir_message(self.request)
                reponse = self.repondre(source, demande)
                modbus.envoyer_message(self.request, numero, unite, reponse)
        except OSError:
            pass  # L'équipement a terminé et fermé la connexion.

    def repondre(self, source, demande):
        fonction = demande[0]
        if fonction not in (modbus.LIRE, modbus.ECRIRE):
            return self.refuser(fonction, 1)
        if len(demande) != 5:
            return self.refuser(fonction, 3)
        registre, valeur = struct.unpack(">HH", demande[1:])
        if fonction == modbus.LIRE:
            return self.lire(registre, valeur)
        erreur = self.convoyeur.ecrire(registre, valeur)
        journal.noter(
            source, nommer_ordre(registre, valeur), "REFUSE" if erreur else "EXECUTE"
        )
        # Pour un ordre exécuté, Modbus renvoie une copie de la demande.
        return self.refuser(fonction, erreur) if erreur else demande

    def lire(self, premier, nombre):
        registres = self.convoyeur.registres()
        if not 1 <= nombre <= 125:
            return self.refuser(modbus.LIRE, 3)
        demandes = range(premier, premier + nombre)
        if any(registre not in registres for registre in demandes):
            return self.refuser(modbus.LIRE, 2)
        valeurs = [registres[registre] for registre in demandes]
        return struct.pack(f">BB{nombre}H", modbus.LIRE, 2 * nombre, *valeurs)

    @staticmethod
    def refuser(fonction, erreur):
        return bytes([fonction | 0x80, erreur])


class ServeurAutomate(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


# --- Écran opérateur (page web) ---------------------------------------------

class Page(BaseHTTPRequestHandler):
    code_attendu = ""

    def _repondre(self, statut, contenu, type_contenu="application/json"):
        self.send_response(statut)
        self.send_header("Content-Type", type_contenu + "; charset=utf-8")
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(contenu)

    def do_GET(self):
        if self.path == "/etat":
            registres = modbus.lire(SUPERVISION)
            etat = {
                "en_marche": bool(registres[MARCHE]),
                "vitesse": registres[VITESSE],
                "bonnes": registres[PIECES_BONNES],
                "tombees": registres[PIECES_TOMBEES],
                "journal": list(journal.lignes),
            }
            self._repondre(200, json.dumps(etat).encode())
        elif self.path.split("?")[0] == "/":
            self._repondre(200, (DOSSIER / "page.html").read_bytes(), "text/html")
        else:
            self._repondre(404, b"{}")

    def do_POST(self):
        if self.path != "/commande":
            self._repondre(404, b"{}")
            return
        try:
            taille = int(self.headers.get("Content-Length", 0))
            ordre = json.loads(self.rfile.read(taille))
            registre = {"marche": MARCHE, "vitesse": VITESSE}[ordre["reglage"]]
            valeur, code = int(ordre["valeur"]), str(ordre["code"]).strip()
            if not 0 <= valeur <= 65535:
                raise ValueError
        except (ValueError, KeyError, TypeError):
            self._repondre(400, b"{}")
            return
        if code != self.code_attendu:
            # L'écran bloque l'ordre : l'automate ne le reçoit jamais.
            journal.noter(
                ECRAN, nommer_ordre(registre, valeur), "REFUSE (code incorrect)"
            )
            self._repondre(403, b"{}")
            return
        try:
            modbus.ecrire(ECRAN, registre, valeur)
        except modbus.OrdreRefuse:
            self._repondre(400, b"{}")
            return
        self._repondre(200, b"{}")

    def log_message(self, *args):
        pass  # Garde le terminal lisible.


def demarrer():
    vitesse, Page.code_attendu = lire_reglages()
    Automate.convoyeur = Convoyeur(vitesse)
    try:
        page = ThreadingHTTPServer(("127.0.0.1", PORT_PAGE), Page)
        automate = ServeurAutomate(
            (modbus.adresse_locale(modbus.AUTOMATE), modbus.PORT_MODBUS), Automate
        )
    except OSError:
        raise SystemExit("La mini-usine tourne déjà dans un autre terminal.")
    threading.Thread(target=automate.serve_forever, daemon=True).start()
    print("La mini-usine est démarrée.")
    print("Ouvrez-la avec le bouton « Open in Browser », ou depuis l'onglet PORTS.")
    print("Pour l'éteindre : Ctrl + C")
    print("\nLes ordres reçus s'affichent ci-dessous.", flush=True)
    try:
        page.serve_forever()
    except KeyboardInterrupt:
        print("\nLa mini-usine est éteinte.")


if __name__ == "__main__":
    demarrer()
