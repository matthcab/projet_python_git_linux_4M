# MarketPulse

MarketPulse compare la performance de BNP Paribas et de Société Générale à celle du CAC 40 sur un an.

[Voir le cadrage du projet](docs/PROJECT_SCOPE.md)
## Installation sous Linux

Prérequis : Python 3.12. Depuis la racine du dépôt, lancez :

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Vérifications

Avec l’environnement activé, lancez depuis la racine du dépôt :

```bash
ruff check .
ruff format --check .
python -m pytest -q
```

## Lancement du dashboard

Une fois le dashboard intégré, lancez-le avec :

```bash
./scripts/run.sh
```

Pour la démo hors ligne avec les données fictives :

```bash
./scripts/run.sh --demo
```

Le dashboard est encore en cours de développement. Les commandes de lancement seront testées après son intégration.
