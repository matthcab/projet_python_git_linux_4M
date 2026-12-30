# MarketPulse

MarketPulse compare la performance de BNP Paribas et de Société Générale à celle du CAC 40 sur un an.

[Voir le cadrage du projet](docs/PROJECT_SCOPE.md)

## Installation sous Linux

Prérequis : Python 3.12. Clonez le dépôt, puis entrez dans son répertoire :

```bash
git clone https://github.com/matthcab/projet_python_git_linux_4M.git
cd projet_python_git_linux_4M
```

Depuis la racine du dépôt, lancez :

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

Depuis la racine du dépôt, lancez le dashboard avec les données Yahoo Finance :

```bash
./scripts/run.sh
```

Ce mode nécessite un accès à Internet et dépend de la disponibilité de Yahoo Finance. Pour la démo hors ligne avec les données fictives :

```bash
./scripts/run.sh --demo
```

Ouvrez http://127.0.0.1:8050 dans le navigateur. Utilisez Ctrl+C dans le terminal pour arrêter le serveur. Le mode démo affiche des données fictives.
