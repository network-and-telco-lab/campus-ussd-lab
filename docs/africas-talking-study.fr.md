# Étude Africa's Talking — consultée le 10 décembre 2026

Cette note est une synthèse de sources officielles accessibles à la date indiquée. Les URLs de développeurs demandées ont affiché une vérification Cloudflare dans l'environnement ; leurs détails ont donc été recoupés avec le centre d'aide officiel et les dépôts officiels, sans présenter une ancienne page comme une règle actuelle.

## Produits et périmètre utile

Le profil GitHub officiel décrit SMS, USSD, voix, airtime/data et paiements comme des familles d'APIs. Pour ce laboratoire, seul USSD entrant est nécessaire. La page officielle d'aide liste également WhatsApp et les catégories par pays. Source : [profil GitHub Africa's Talking](https://github.com/AfricasTalkingLtd), consulté le 10/12/2026.

## Protocole USSD confirmé

Le callback reçoit un POST et les champs `sessionId`, `serviceCode`, `phoneNumber` et `text`. `sessionId` identifie la session, `serviceCode` le code USSD et `text` la saisie de l'abonné. Une réponse qui commence par `CON` continue la session ; `END` la termine. Un statut HTTP 4xx ou une réponse mal formée peut terminer proprement la session. Source officielle historique maintenue dans le centre d'aide : [collection USSD](https://help.africastalking.com/en/collections/150775-ussd), et exemple publié dans une ressource officielle/communautaire référencée par le centre, consultés le 10/12/2026.

Le dépôt applique `application/x-www-form-urlencoded` et `text` cumulatif séparé par `*`, comportement documenté par les exemples de callback. Les commandes `0`/`00` sont des choix de ce projet, pas des commandes Africa's Talking universelles.

## Sandbox, canal et callbacks

Le guide sandbox indique : créer un compte sur `account.africastalking.com/apps/sandbox`, créer une ressource, puis tester dans le simulateur web, pas sur un téléphone réel. Il demande un serveur publiquement joignable ; un tunnel HTTPS peut convenir. Source : [How do I get started on the Sandbox?](https://help.africastalking.com/en/articles/1170660-how-do-i-get-started-on-the-africa-s-talking-sandbox), consulté le 10/12/2026.

Pour un canal attribué, le callback URL est enregistré dans la section USSD/Service Codes. L'events URL est distincte et reçoit des paramètres de fin de session comme statut, coût et durée lorsque disponibles. Source : [How do I go live with USSD](https://help.africastalking.com/en/articles/9915125-how-do-i-go-live-with-ussd) et [What is an events URL?](https://help.africastalking.com/en/articles/11462712-what-is-an-events-url), consultés le 10/12/2026. Le projet n'implémente pas un events endpoint car il n'est pas nécessaire au parcours principal ; cela reste une extension documentée.

## Durée, longueur et débit : ne pas universaliser

Le centre d'aide précise que durée et limites dépendent du telco. Un ancien article donne, pour le Kenya, des exemples de 180 secondes et de timeouts variables ; un autre donne 160/184 caractères pour certains menus et 80/90 caractères pour certaines saisies. Ces nombres ne sont pas transposés au Cameroun. Sources : [durée au Kenya](https://help.africastalking.com/en/articles/1284071-what-is-the-duration-of-a-ussd-session-for-kenyan-telcos) et [limites au Kenya](https://help.africastalking.com/en/articles/1284096-what-is-the-character-limit-for-ussd-menus-and-user-input-in-kenya), consultées le 10/12/2026. Le code garde donc les messages courts et la pagination applicative.

## Pays et Cameroun

La liste officielle consultée en mai 2025 recense des produits live pour plusieurs pays, dont Kenya, Uganda, Tanzania, Rwanda, Malawi, Zambia, Nigeria, Ghana et South Africa ; le Cameroun n'y apparaît pas. Cela ne prouve pas une impossibilité éternelle, mais signifie que la couverture et les opérateurs camerounais doivent être confirmés auprès d'Africa's Talking avant toute promesse. Source : [Which countries are Africa's Talking products in?](https://help.africastalking.com/en/articles/2727792-which-countries-are-africa-s-talking-products-in), consultée le 10/12/2026.

## Protection du callback

Les sources consultées parlent de disponibilité publique HTTPS, permissions et éventuellement whitelist lorsque l'hébergeur bloque un callback 403. Elles ne confirment pas ici une signature HMAC ou un header obligatoire pour USSD. Le projet n'invente donc ni signature ni header : il valide la forme, limite les données, évite les logs sensibles et recommande HTTPS/tunnel en sandbox. Source : [403 callback](https://help.africastalking.com/en/articles/1284121-why-is-my-callback-returning-a-status-403-response), consultée le 10/12/2026.

## SDK et clé API

Un callback USSD entrant peut fonctionner sans SDK et sans clé API : la passerelle appelle une URL et attend une réponse `CON`/`END`. Le SDK officiel Python existe dans [AfricasTalkingLtd/africastalking-python](https://github.com/AfricasTalkingLtd/africastalking-python), consulté le 10/12/2026, mais ce laboratoire ne fait aucun appel sortant. Une clé est à prévoir pour des actions API initiées par l'application, pas pour cette boucle de callback minimale. Ne jamais mettre une clé dans le dépôt ou une capture.

## Ancien, actuel, à vérifier

* Confirmé par une source actuelle accessible : sandbox et simulateur web, callback/event URL, séparation sandbox/live, champs et préfixes USSD, produits/pays publiés par le centre d'aide.
* Ressources anciennes mais encore utiles pédagogiquement : articles 2017–2020 sur les limites, durées, 403 et exemples Flask. Elles sont citées comme anciennes et ne sont pas généralisées.
* À vérifier avant production : disponibilité exacte au Cameroun, opérateurs, code attribué, limites locales, SLA, prix, délai d'activation, politique de whitelist et paramètres d'events du compte.
* Choix du projet : SQLite, HMAC local du numéro, conventions `0`/`00`, données fictives, réponses courtes, aucune dépendance SDK.

