# Mes réponses : atelier 2

Écrivez à la place des points de suspension. Une ou deux phrases suffisent.

**Prénom ou binôme :** …Yam

## Question 1 (étape 3)

Notez votre mesure de la production normale.

- Pièces bonnes en 30 secondes : …12
- Pièces tombées en 30 secondes : …0

## Question 2 (étape 4)

Que contient le message envoyé à l'automate ? Quelles informations manquent pour savoir si l'émetteur a le droit de donner cet ordre ?

…Message envoyé : fonction 6 (écrire), registre 1, valeur 0
il manque un mot de passe

## Question 3 (étape 5)

Notez votre mesure avec la vitesse au maximum.

- Pièces bonnes en 30 secondes : …6
- Pièces tombées en 30 secondes : …24

Quelles seraient les conséquences dans une vraie usine, pour la production et pour les personnes ?

…risques liés à la sécurité des personnes et pour la production : dégradation de la performance de l'usine (production de plus de pièces defectueuses que de pieces bonnes)

## Question 4 (étape 6)

Complétez le rapport d'incident à l'aide du journal.

| | Première attaque | Deuxième attaque |
|---|---|---|
| Heure | 11:25:47… | 11:30:43 |
| Adresse du poste | 192.168.1.66… | 192.168.1.66 |
| Ordre envoyé | ARRETER | VITESSE=10 |
| Résultat | EXECUTE | EXECUTE |

Comment savez-vous que ce poste n'aurait pas dû donner d'ordre ?

Il n'est pas dans la liste des équipements autorisées sur le réseau

## Question 5 (étape 7)

L'écran opérateur demande un code. Pourquoi ce code n'a-t-il pas empêché l'attaque ?

Pcq le pirate a passé ses commandes sans passer par l'écran opérateur, diretcement via les commandes de l'automate (injection en ligne de commande)

## Question 6 (étape 7)

Proposez deux moyens d'empêcher cette attaque. Quels équipements doivent pouvoir donner des ordres à l'automate ? Lesquels ont seulement besoin de lire ?

…ne pas donner accès au fichier "modbus.py" qui permet de controler l'automate sans mot de passe
...interdire l'accès à l'automate à tout équipement qui ne serait pas autorisé sur le réseau
..définir des droits d'accès plus fin avec droits de lecture seule ou de modification affectés à chaque équipement du réseau
