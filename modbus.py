"""Parle à l'automate de la mini-usine avec le protocole Modbus.

Commandes, dans un deuxième terminal :
    python3 modbus.py lire
    python3 modbus.py ecrire REGISTRE VALEUR
    python3 modbus.py mesurer

Les messages sont de vrais messages Modbus TCP, mais cet outil ne connaît
qu'une adresse : celle de l'automate simulé par usine.py, dans cet ordinateur.
"""
import socket
import struct
import sys
import time

AUTOMATE = "192.168.1.10"
POSTE_INCONNU = "192.168.1.66"
PORT_MODBUS = 5020  # Le port habituel, 502, demande des droits particuliers.

LIRE, ECRIRE = 3, 6  # Numéros de fonction définis par Modbus.
MARCHE, VITESSE, PIECES_BONNES, PIECES_TOMBEES = 1, 2, 3, 4
NOMS = {
    MARCHE: "marche (1) ou arrêt (0)",
    VITESSE: "vitesse, de 1 à 10",
    PIECES_BONNES: "pièces bonnes",
    PIECES_TOMBEES: "pièces tombées",
}
DUREE_MESURE = 30  # secondes

REFUS = {
    1: "cette fonction n'existe pas dans cet automate",
    2: "ce registre n'existe pas, ou il ne peut pas être modifié",
    3: "cette valeur n'est pas permise pour ce registre",
}


class OrdreRefuse(Exception):
    """L'automate a répondu par un refus Modbus."""


# --- Réseau simulé ----------------------------------------------------------
# Chaque équipement a sa propre adresse, à l'intérieur de cet ordinateur :
# 192.168.1.66 dans l'usine correspond à 127.0.0.66 ici.

def adresse_locale(adresse_usine):
    return "127.0.0." + adresse_usine.rsplit(".", 1)[1]


def adresse_usine(adresse_locale):
    return "192.168.1." + adresse_locale.rsplit(".", 1)[1]


# --- Messages Modbus TCP ----------------------------------------------------

def recevoir(connexion, taille):
    octets = b""
    while len(octets) < taille:
        morceau = connexion.recv(taille - len(octets))
        if not morceau:
            raise ConnectionError("connexion fermée")
        octets += morceau
    return octets


def recevoir_message(connexion):
    """Renvoie (numéro d'échange, unité, contenu)."""
    numero, protocole, taille, unite = struct.unpack(">HHHB", recevoir(connexion, 7))
    if protocole != 0 or not 2 <= taille <= 254:
        raise ConnectionError("ce n'est pas un message Modbus")
    return numero, unite, recevoir(connexion, taille - 1)


def envoyer_message(connexion, numero, unite, contenu):
    entete = struct.pack(">HHHB", numero, 0, len(contenu) + 1, unite)
    connexion.sendall(entete + contenu)


def demander(source, fonction, registre, valeur):
    """Envoie une demande à l'automate depuis l'adresse source."""
    with socket.create_connection(
        (adresse_locale(AUTOMATE), PORT_MODBUS),
        timeout=3,
        source_address=(adresse_locale(source), 0),
    ) as connexion:
        envoyer_message(connexion, 1, 1, struct.pack(">BHH", fonction, registre, valeur))
        _, _, reponse = recevoir_message(connexion)
    if reponse[0] != fonction:
        raise OrdreRefuse(REFUS.get(reponse[1], "raison inconnue"))
    return reponse


def lire(source):
    """Renvoie la valeur de chaque registre : {numéro: valeur}."""
    reponse = demander(source, LIRE, MARCHE, len(NOMS))
    return dict(zip(NOMS, struct.unpack(f">{len(NOMS)}H", reponse[2:])))


def ecrire(source, registre, valeur):
    demander(source, ECRIRE, registre, valeur)


# --- Commandes --------------------------------------------------------------

def commande_lire():
    print("Message envoyé : fonction 3 (lire), registres 1 à 4\n")
    valeurs = lire(POSTE_INCONNU)
    print("REGISTRE  VALEUR  SIGNIFICATION")
    for registre, valeur in valeurs.items():
        print(f"{registre:<8}  {valeur:<6}  {NOMS[registre]}")


def commande_ecrire(registre, valeur):
    print(f"Message envoyé : fonction 6 (écrire), registre {registre}, valeur {valeur}\n")
    try:
        ecrire(POSTE_INCONNU, registre, valeur)
    except OrdreRefuse as refus:
        print(f"L'automate a refusé : {refus}.")
    else:
        print("L'automate a obéi.")


def commande_mesurer():
    print(f"Mesure de la production. Patientez {DUREE_MESURE} secondes...", flush=True)
    avant = lire(POSTE_INCONNU)
    time.sleep(DUREE_MESURE)
    apres = lire(POSTE_INCONNU)
    print(f"\nEn {DUREE_MESURE} secondes :")
    for registre in (PIECES_BONNES, PIECES_TOMBEES):
        # Un registre Modbus revient à zéro après 65535.
        print(f"  {NOMS[registre]} : {(apres[registre] - avant[registre]) % 65536}")


def principal(arguments):
    try:
        match arguments:
            case ["lire"]:
                commande_lire()
            case ["mesurer"]:
                commande_mesurer()
            case ["ecrire", registre, valeur] if (
                registre.isdecimal() and valeur.isdecimal()
                and int(registre) <= 65535 and int(valeur) <= 65535
            ):
                commande_ecrire(int(registre), int(valeur))
            case _:
                raise SystemExit(
                    "Commande non reconnue. Commandes possibles :\n"
                    "  python3 modbus.py lire\n"
                    "  python3 modbus.py ecrire 1 0     (registre, puis valeur)\n"
                    "  python3 modbus.py mesurer"
                )
    except OSError:
        raise SystemExit(
            "L'automate ne répond pas. "
            "Lancez d'abord python3 usine.py dans un autre terminal."
        )


if __name__ == "__main__":
    try:
        principal(sys.argv[1:])
    except KeyboardInterrupt:
        print("\nCommande interrompue.")
