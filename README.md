# Atelier 2 : prendre la main sur le convoyeur

**Durée :** 1 h 30 environ. **Niveau :** débutant, après l'atelier 1. Il n'y a rien à programmer.

À l'atelier 1, vous avez écouté le réseau. Ici, vous passez à l'action : depuis un poste qui n'a rien à faire là, vous allez donner des ordres à l'automate. Vous chercherez ensuite les traces de l'attaque et le moyen de l'empêcher.

Trois mots à connaître :

- **Modbus :** un langage très répandu dans l'industrie. Il sert à lire l'état d'un automate et à lui donner des ordres.
- **Registre :** une case numérotée dans la mémoire de l'automate. Chaque case contient un nombre.
- **Journal :** la liste des ordres reçus, avec l'heure, l'émetteur et le résultat.

> ⚠️ Vous attaquez ici une usine simulée, faite pour cela. Envoyer un ordre à un équipement réel sans autorisation est puni par la loi (articles 323-1 et suivants du Code pénal) et peut blesser quelqu'un.

## Étape 1 : ouvrir votre espace de travail

Ce sont les mêmes gestes qu'aux ateliers précédents.

1. En haut de la page de cet atelier, cliquez sur **Use this template**, puis **Create a new repository**.
2. Donnez-lui un nom, par exemple `mon-atelier-2`, choisissez **Private**, puis validez.
3. Dans votre copie, cliquez sur le bouton vert **Code**, puis sur l'onglet **Codespaces**, puis sur **Create codespace on main**.

✅ Vous voyez la liste des fichiers à gauche et une zone **TERMINAL** en bas.

## Étape 2 : démarrer l'usine

1. Dans le terminal, tapez cette ligne, puis appuyez sur Entrée :

   ```
   python3 usine.py
   ```

2. Un message apparaît en bas à droite. Cliquez sur **Open in Browser**. L'écran opérateur s'ouvre dans un nouvel onglet.

   > Message disparu ? Ouvrez l'onglet **PORTS**, à côté de **TERMINAL**. Sur la ligne « Mini-usine », cliquez sur l'icône en forme de globe.

3. Sur l'écran opérateur, cliquez sur **Arrêter** sans taper de code.

✅ L'ordre est refusé et le convoyeur continue d'avancer. L'écran opérateur est bien protégé par un code.

## Étape 3 : parler à l'automate

Imaginez maintenant qu'une personne branche son ordinateur portable sur une prise réseau libre de l'atelier. Ce **poste inconnu**, c'est vous.

1. En haut à droite de la zone **TERMINAL**, cliquez sur **+** pour ouvrir un deuxième terminal. L'usine continue de tourner dans le premier.
2. Dans ce nouveau terminal, demandez à l'automate ce que contiennent ses registres :

   ```
   python3 modbus.py lire
   ```

3. Comparez la réponse avec l'écran opérateur.

   | Registre | Ce qu'il contient | Peut-on le modifier ? |
   |---|---|---|
   | 1 | Marche (1) ou arrêt (0) | Oui |
   | 2 | Vitesse, de 1 à 10 | Oui |
   | 3 | Nombre de pièces bonnes | Non |
   | 4 | Nombre de pièces tombées | Non |

4. Mesurez la production normale pendant 30 secondes :

   ```
   python3 modbus.py mesurer
   ```

5. Ouvrez le fichier `REPONSES.md` dans la liste de gauche et répondez à la **question 1**. Le fichier s'enregistre tout seul.

✅ L'automate a répondu à un poste qu'il ne connaît pas, sans demander de code.

## Étape 4 : arrêter le convoyeur

Gardez l'écran opérateur visible pendant cette étape.

1. Écrivez la valeur 0 dans le registre 1 :

   ```
   python3 modbus.py ecrire 1 0
   ```

2. Regardez l'écran opérateur.

   ✅ Le convoyeur est arrêté, et vous n'avez donné aucun code.

3. Dans le terminal, relisez la ligne « Message envoyé », puis répondez à la **question 2**.
4. Jouez maintenant le rôle de l'opérateur : sur l'écran, tapez le code `tapis-42`, puis cliquez sur **Démarrer**.

✅ Le convoyeur est reparti.

## Étape 5 : changer la vitesse

Un arrêt se remarque tout de suite. Un mauvais réglage est plus discret.

1. Réglez la vitesse au maximum :

   ```
   python3 modbus.py ecrire 2 10
   ```

2. Mesurez de nouveau la production :

   ```
   python3 modbus.py mesurer
   ```

3. Comparez avec votre première mesure, puis répondez à la **question 3**.

✅ Le convoyeur va plus vite, mais il produit moins de pièces bonnes.

## Étape 6 : mener l'enquête

Changez de rôle : vous êtes maintenant responsable de la maintenance. Le convoyeur s'est arrêté, puis s'est emballé. Que s'est-il passé ?

1. Sur l'écran opérateur, lisez le **Journal des ordres**. L'ordre le plus récent est en haut.
2. Comparez les adresses de la colonne **De** avec le tableau **Équipements autorisés sur le réseau**, juste en dessous.
3. Répondez à la **question 4**.

✅ Vous avez trouvé l'heure des deux attaques, l'adresse du poste et les ordres envoyés.

## Étape 7 : rétablir la production et réfléchir

1. Sur l'écran opérateur, tapez le code `tapis-42`, choisissez la vitesse `4`, puis cliquez sur **Régler la vitesse**.

   ✅ La page affiche de nouveau « 4 / 10 ».

2. Depuis le terminal, essayez une dernière fois d'arrêter le convoyeur :

   ```
   python3 modbus.py ecrire 1 0
   ```

3. L'attaque fonctionne encore : réparer les dégâts ne supprime pas le défaut. Remettez le convoyeur en marche depuis l'écran opérateur.
4. Répondez aux **questions 5 et 6**. Vos idées serviront de point de départ à l'atelier 3.

## Étape 8 : enregistrer votre travail sur GitHub

1. Dans le deuxième terminal, regardez ce qui a changé :

   ```
   git status
   ```

   Le fichier `REPONSES.md` apparaît comme modifié (*modified*).

2. Tapez ces trois commandes, une par une :

   ```
   git add REPONSES.md
   ```

   ```
   git commit -m "Réponses de l'atelier 2"
   ```

   ```
   git push
   ```

3. Retournez sur la page de votre copie, dans GitHub, et actualisez-la.

✅ Votre message apparaît à côté du fichier `REPONSES.md`.

## Étape 9 : éteindre votre espace de travail

1. Allez sur [github.com/codespaces](https://github.com/codespaces).
2. À droite de votre espace, cliquez sur **…**, puis sur **Stop codespace**.

🎉 C'est terminé. Vous avez vu qu'un code sur l'écran ne protège pas l'automate, et qu'un journal permet de comprendre une attaque.
