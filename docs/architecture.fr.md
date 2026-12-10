# Architecture

Le chemin est : téléphone/simulateur → passerelle Africa's Talking → `POST /ussd` → validation FastAPI → moteur `app/menus.py` → SQLite → texte `CON` ou `END`.

Le fournisseur envoie un formulaire `application/x-www-form-urlencoded`. `text` est cumulatif et utilise `*` comme séparateur dans ce projet. `0` revient dans un sous-menu, `00` revient à l'accueil, et `0` à la racine quitte. Ce sont des conventions de l'application, pas des commandes universelles.

`app/db.py` crée les tables et les données fictives. Les contraintes `UNIQUE` et la transaction `BEGIN IMMEDIATE` protègent les inscriptions concurrentes. Les callbacks identiques sont rejoués depuis la session persistée. Les téléphones sont hachés HMAC et ne sont pas journalisés.

Le SDK Africa's Talking n'est pas requis pour ce callback entrant : aucune API sortante n'est appelée. Un SDK deviendrait utile pour initier SMS, airtime, paiements ou autres produits, avec les identifiants correspondants.

