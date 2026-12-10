# Campus USSD Lab

> Un laboratoire pédagogique indépendant pour comprendre l’USSD en construisant un service étudiant fictif.

Campus USSD Lab constitue un support de travaux pratiques consacré à l’USSD. Il présente le cheminement d’une session entre un terminal, une passerelle télécom et un callback HTTP, puis formalise la gestion de la saisie cumulative et des réponses `CON`/`END`. Le projet utilise Python, FastAPI, SQLite et pytest.

**Projet communautaire indépendant.** Aucune affiliation avec une université, une organisation, un opérateur ou Africa’s Talking n’est revendiquée. Les données affichées sont fictives.

## Plateforme étudiée

Africa’s Talking est une plateforme d’APIs de communication mobile. Elle permet notamment de développer des services SMS, USSD, voix, airtime/data et paiements, selon les produits disponibles dans chaque pays et chez chaque opérateur. Dans ce laboratoire, seul le produit USSD est utilisé : la plateforme transmet les interactions du simulateur à l’URL de callback configurée, puis interprète la réponse texte commençant par `CON` ou `END`.

Ressources officielles : [site Africa’s Talking](https://africastalking.com/), [documentation développeur](https://developers.africastalking.com/), [centre d’aide](https://help.africastalking.com/), [simulateur officiel](https://simulator.africastalking.com:1517/) et [dépôts GitHub officiels](https://github.com/AfricasTalkingLtd). La disponibilité des produits, les limites et la couverture géographique doivent être vérifiées pour le pays et l’opérateur concernés.

## Aperçu

| Élément | Statut |
| --- | --- |
| Callback local `POST /ussd` | Fonctionnel |
| État de santé `GET /health` | Fonctionnel |
| Horaires et annonces | Testés localement |
| Inscriptions d’ateliers | Doublons et capacité protégés |
| Demandes et suivi isolé | Testés localement |
| Sandbox Africa’s Talking | Parcours principaux validés le 10/12/2026 |

## Validation dans le sandbox officiel

Les parcours suivants ont aussi été exécutés dans le simulateur officiel Africa’s Talking avec le canal attribué `*384*53991#` : accueil, horaires, atelier, demande et suivi. Les captures sont disponibles dans [`docs/images/`](docs/images/) et le journal de sessions officiel est visible dans [`17-sessions-sandbox-official.png`](docs/images/17-sessions-sandbox-official.png).

<table>
  <tr>
    <td><img src="docs/images/09-menu-sandbox-official.png" width="220" alt="Menu d’accueil officiel"><br><em>Accueil</em></td>
    <td><img src="docs/images/10-schedule-sandbox-official.png" width="220" alt="Horaires réussis dans le sandbox"><br><em>Horaires</em></td>
    <td><img src="docs/images/11-workshop-sandbox-official.png" width="220" alt="Inscription d’atelier confirmée"><br><em>Atelier</em></td>
  </tr>
  <tr>
    <td><img src="docs/images/12-request-sandbox-official.png" width="220" alt="Demande créée"><br><em>Demande</em></td>
    <td><img src="docs/images/13-followup-sandbox-official.png" width="220" alt="Suivi de demande"><br><em>Suivi</em></td>
    <td><img src="docs/images/16-invalid-choice-sandbox-official.png" width="220" alt="Choix invalide"><br><em>Choix invalide</em></td>
  </tr>
</table>

![Journal des sessions officielles](docs/images/17-sessions-sandbox-official.png)

Un défaut observé pendant la validation a été corrigé : après une saisie cumulative invalide comme `99`, un choix principal comme `1` reprend maintenant le parcours sans exiger une nouvelle session. Le correctif est couvert par un test pytest.

## Démarrage en cinq minutes

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/init_db.py
python3 -m uvicorn app.main:app --reload
```

Dans un autre terminal :

```bash
curl http://127.0.0.1:8000/health

curl -X POST http://127.0.0.1:8000/ussd \
  --data-urlencode sessionId=demo-1 \
  --data-urlencode serviceCode='*000#' \
  --data-urlencode phoneNumber='+237690000001' \
  --data-urlencode text=''

python scripts/simulator.py
```

`--data-urlencode` conserve correctement le caractère `+` du numéro. Le simulateur terminal est un outil pédagogique local, distinct du simulateur officiel Africa’s Talking.

## Parcours disponibles

* `1` Horaires : filière, niveau, journée, horaire court.
* `2` Annonces : annonces courtes et pagination.
* `3` Atelier : places, confirmation, référence, doublons et capacité.
* `4` Demande : catégorie limitée, confirmation et référence.
* `5` Suivi : référence visible uniquement pour le numéro propriétaire.
* `0` Retour dans un sous-menu ou quitter depuis l’accueil ; `00` retour à l’accueil.

## Comprendre le code

```text
téléphone / simulateur
        ↓
passerelle USSD
        ↓ POST application/x-www-form-urlencoded
/ussd → validation → moteur de menus → SQLite
        ↓
réponse text/plain : CON ou END
```

* [`app/main.py`](app/main.py) — endpoints HTTP et réponse texte.
* [`app/menus.py`](app/menus.py) — transitions et parcours métier.
* [`app/db.py`](app/db.py) — schéma, données de démonstration et transactions.
* [`tests/test_ussd.py`](tests/test_ussd.py) — scénarios reproductibles.

Le callback entrant n’a pas besoin du SDK Africa’s Talking ni d’une clé API : ce projet ne déclenche aucune API sortante.

## Vérifier le projet

```bash
python3 -m pytest -q
python3 -m compileall -q app scripts tests
```

Versions effectivement testées : Python 3.13.15, FastAPI 0.115.6, Uvicorn 0.34.0, pytest 8.3.4 et HTTPX 0.28.1. La CI cible aussi Python 3.12.

## Parcours pédagogique

1. Lire [l’étude Africa’s Talking](docs/africas-talking-study.fr.md).
2. Suivre le [tutoriel complet](docs/tutorial.fr.md).
3. Étudier [l’architecture HTTP](docs/architecture.fr.md).
4. Reproduire les [tests et scénarios](docs/testing.fr.md).
5. Faire les [exercices progressifs](docs/exercises.fr.md).
6. Consulter le [diagnostic](docs/troubleshooting.fr.md) et les [notes de production](docs/production-notes.fr.md).

## Sandbox officiel

Le sandbox officiel nécessite une URL HTTPS publiquement joignable, un compte, une application et un canal effectivement attribué. Le code USSD d’un exemple local ne doit jamais être présenté comme actif.

Les parcours principaux sont validés dans le sandbox officiel. La récupération après `99 → 1` a été corrigée localement et doit encore être rejouée dans le sandbox ; la capture actuelle documente l’échec observé avant correction.

## Limites importantes

Ce laboratoire ne gère ni paiement, ni notes, ni données étudiantes sensibles. Un numéro reçu dans un callback est utile pour isoler une session, mais ne constitue pas une authentification forte. Pour un vrai service, il faudrait ajouter gestion des secrets, HTTPS durable, sauvegardes, observabilité sans données personnelles, politique de conservation, validation pays/opérateur, limites de débit et revue juridique.

## Contribuer

Consulter [`CONTRIBUTING.md`](CONTRIBUTING.md) et [`SECURITY.md`](SECURITY.md). Le code original est sous licence [MIT](LICENSE). Le dépôt est volontairement indépendant et transférable.

