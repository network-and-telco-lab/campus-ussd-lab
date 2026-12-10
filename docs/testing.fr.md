# Tests et démonstration

Les versions effectivement testées ici sont Python 3.13.15, FastAPI 0.115.6, Uvicorn 0.34.0, pytest 8.3.4 et HTTPX 0.28.1. La CI cible aussi Python 3.12, supporté par ce code.

```bash
python -m pytest -q
```

Les tests couvrent santé, accueil, choix invalide, navigation, doublon, capacité, isolation et champ manquant. Pour une démo réelle : démarrer Uvicorn, exécuter `python scripts/simulator.py`, puis choisir `1`, `1`, `1`, `1` pour un exemple de parcours. Les commandes `curl` encodent `+` avec `--data-urlencode`, ce qui évite qu'il devienne un espace.

## Validation sandbox officielle

Le canal `*384*53991#` a été testé dans le simulateur officiel le 10 décembre 2026. Le journal Africa’s Talking confirme des sessions `Success` à 12:07–12:09 pour les horaires, l’atelier, la création d’une demande et son suivi. L’ancienne session de 11:48 est `Failed` avec `503 Tunnel Unavailable`, avant le redémarrage du tunnel.

Le choix invalide `99` est affiché correctement. Dans cette exécution, saisir ensuite `1` n’a pas récupéré le parcours car le moteur recevait la saisie cumulative. Le code local corrige désormais cette transition et le test `test_invalid_cumulative_choice_recovers_on_next_main_choice` la couvre ; il reste à rejouer ce cas dans le sandbox officiel.

