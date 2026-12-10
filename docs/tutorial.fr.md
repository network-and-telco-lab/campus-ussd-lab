# Tutoriel : un service étudiant par USSD

## 1. Comprendre le trajet

Un téléphone ou le simulateur officiel dialogue avec une passerelle télécom. Celle-ci envoie un POST formulaire au callback public. Notre application valide les champs, reconstruit la saisie cumulative, appelle le moteur de menus et renvoie immédiatement du texte commençant par `CON` (session continue) ou `END` (session terminée).

Avant de lire le code, lancez `/health`, puis le simulateur local. Le code complet du callback est dans [`app/main.py`](../app/main.py), le moteur dans [`app/menus.py`](../app/menus.py), et la persistance dans [`app/db.py`](../app/db.py).

## 2. Installer et vérifier

Utilisez Python 3.12 et `pip install -r requirements.txt`. Initialisez avec `python scripts/init_db.py`, lancez Uvicorn, puis vérifiez `{"status":"ok"}`. Ensuite `python scripts/simulator.py` : il est local et ne contacte pas Africa's Talking.

## 3. Lire un callback

Un exemple de formulaire : `sessionId=demo&serviceCode=*000%23&phoneNumber=%2B237690000001&text=1%2A1`. Le serveur accepte `application/x-www-form-urlencoded`; `text` devient `1*1`. La réponse ne doit pas contenir d'HTML et doit commencer par `CON` ou `END`.

## 4. Tester un parcours

Accueil → `1` Horaires → `1` filière → `1` niveau → `1` journée. Pour les ateliers, `3 → 1 → 1`. Pour une demande, `4 → 1 → 1`; copiez la référence fictive affichée puis `5 → référence` dans une nouvelle session du même numéro. Un autre numéro ne voit pas le statut.

## 5. Sandbox officiel, séparé du local

Créer un compte et une application sandbox, créer un canal USSD, exposer le serveur par HTTPS (par exemple un tunnel), puis renseigner l'URL complète `/ussd` dans le canal. Ouvrir le simulateur officiel `https://simulator.africastalking.com:1517/`, sélectionner le canal réellement attribué et exécuter un parcours. Ne jamais remplacer ce canal par un code d'exemple. Le dépôt n'a pas de preuve sandbox tant qu'un accès et un canal n'ont pas été fournis.

## Vérifications pédagogiques

À chaque étape, vérifier le préfixe `CON`/`END`, le `sessionId` constant, la saisie cumulative, puis les lignes SQLite. En production, ajouter authentification opérateur, contrôles de confidentialité, sauvegardes et validation du pays/opérateur.

