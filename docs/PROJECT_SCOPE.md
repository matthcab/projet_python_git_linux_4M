# MarketPulse — BNP Paribas et Société Générale face au CAC 40

**ESILV · A4 Ingénierie financière · Cadrage du projet (M0)**  
**Proposition du 19 décembre 2026**  
**Rendu : 30 décembre 2026.** 

[Dépôt de l’équipe](https://github.com/matthcab/projet_python_git_linux_4M) · [Issues GitHub](https://github.com/matthcab/projet_python_git_linux_4M/issues) 

## 1. Ce qu’on veut savoir

Sur un an, est-ce que BNP Paribas et Société Générale ont fait mieux que le CAC 40 ? De combien de points de pourcentage chaque action a-t-elle fait mieux ou moins bien que l’indice ?

Le tableau de bord s’adresse à quelqu'un qui veut comparer deux banques françaises au CAC40. Les deux actions sont cotées à Paris, en euros, et appartiennent au même secteur. Le CAC 40 représente plusieurs secteurs et comprend aussi les deux banques. On mesure les écarts de performance observés sur la période.

| Série | Ticker Yahoo Finance | Marché et unité |
|---|---|---|
| BNP Paribas | `BNP.PA` | Euronext Paris, euros |
| Société Générale | `GLE.PA` | Euronext Paris, euros |
| CAC 40 | `^FCHI` | Euronext Paris, points |


## 2. Données et calculs

On prévoit de récupérer un an de clôtures quotidiennes sur Yahoo Finance avec `yfinance`. On vérifiera que l’historique est disponible pour les trois symboles. La fenêtre couvre douze mois calendaires et s’arrête à la dernière séance terminée. Le dashboard indiquera les dates réellement utilisées, le nombre d’observations et la date de récupération.

On utilisera le champ `Close` avec `auto_adjust=False`. Le CAC 40 classique est un indice de prix, donc on compare aussi les deux actions **hors dividendes**. On vérifiera le traitement des divisions d’actions pour éviter d’ajuster deux fois les mêmes cours.

On ramènera chaque observation à sa date de séance à Paris, puis on triera les données et on contrôlera les doublons. On gardera uniquement les dates où les trois séries ont une clôture valide et strictement positive. Les week-ends, jours fériés et cours absents restent sans observation. Si deux valeurs se contredisent pour la même date, on signalera le problème. On vérifiera les dates écartées et la période réellement couverte pour avertir si l’historique est incomplet. Si une série manque, si Yahoo Finance échoue ou s’il reste moins de deux dates communes, le dashboard affichera le problème et masquera les résultats. Un mode hors ligne activé avec `--demo` affichera la mention **Données fictives**.

On recalcule les indicateurs quand on change de période. Pour chaque série, le prix de départ est la première clôture commune dans la période choisie.

| Indicateur | Calcul |
|---|---|
| Base 100 | 100 × prix du jour / prix de départ |
| Rendement entre deux observations | (prix du jour / prix de l’observation précédente − 1) × 100 |
| Performance cumulée | (prix du jour / prix de départ − 1) × 100 |
| Écart face au CAC 40 | Performance cumulée de l’action moins celle de l’indice, en points de pourcentage |

Le premier rendement reste vide. Si une date manque, le rendement entre deux observations peut couvrir plusieurs séances. Les écarts sont calculés avant arrondi.

**Exemple pour les tests.** Si BNP passe de 50 à 55 €, Société Générale de 40 à 38 € et le CAC 40 de 8 000 à 8 160 points, les bases 100 finissent à 110, 95 et 102. BNP fait **+8 points** de mieux que l’indice et Société Générale fait **7 points** de moins.

## 3. Ce que le dashboard doit afficher

- La source des données, leur fréquence, les dates utilisées, le mode de données et la mention **Hors dividendes**.
- Un sélecteur de période avec **1, 3, 6 ou 12 mois**, réglé sur 12 mois au départ. Le graphique et les indicateurs se mettent à jour ensemble.
- Les trois performances cumulées, puis l’écart de chaque banque face au CAC 40, avec son signe.
- Un graphique en base 100 avec les trois courbes, une légende et l’indice en pointillés. Au survol, on voit la date, le cours ou le niveau de l’indice et le rendement depuis l’observation précédente.
- Les avertissements au-dessus du graphique. En cas d’erreur, les anciens chiffres sont retirés de l’écran.

## 4. Qui fait quoi

| Membre | Rôle |
|---|---|
| Matthieu Lacoste (`matthcab`) | Structure du projet, environnement Linux et documentation |
| Mathieu Caron (`mathieucaronn`) | Récupération et nettoyage des données |
| Matthieu Labbé (`matthieulbb`) | Dashboard Dash |
| Mayeul Bonnaud (`OxR0n`) | Calculs financiers, tests et GitHub Actions |

**Référent :** Matthieu Lacoste


| Ticket | Travail prévu | Responsable | Relecture | Dépend de | Comment on sait que c’est fini |
|---|---|---|---|---|---|
| [T1 · M0 (#1)](https://github.com/matthcab/projet_python_git_linux_4M/issues/1) | Cadrage dans `docs/PROJECT_SCOPE.md` et lien dans le README | `matthcab` | `OxR0n` | Accord de l’équipe | Validation datée, rôles confirmés et Issues liées |
| [T2 · M1 (#2)](https://github.com/matthcab/projet_python_git_linux_4M/issues/2) | Structure du dépôt, dépendances, environnement Linux et lancement dans `scripts/` | `matthcab` | `mathieucaronn` | T1 | Sur un clone neuf, on peut installer les dépendances, importer les modules disponibles et lancer un premier test local |
| [T3 · M1 (#3)](https://github.com/matthcab/projet_python_git_linux_4M/issues/3) | Mettre en place GitHub Actions pour lancer Ruff et pytest | `OxR0n` | `matthcab` | T2 | Une PR lance Ruff et pytest sous Linux avec des données locales, sans appeler Yahoo Finance |
| [T4 · M1 (#4)](https://github.com/matthcab/projet_python_git_linux_4M/issues/4) | Format des données et jeux d’exemple dans `tests/fixtures/` | `mathieucaronn` | `matthieulbb` | T2 | Même format pour trois cas utilisables hors ligne : trois séries complètes, une date absente et un jeu vide |
| [T5 · M2 (#5)](https://github.com/matthcab/projet_python_git_linux_4M/issues/5) | Récupération, nettoyage et alignement dans `src/data/` | `mathieucaronn` | `OxR0n` | T4 | Historique des trois symboles vérifié et cas de dates manquantes, de doublons et de données invalides couverts |
| [T6 · M2 (#6)](https://github.com/matthcab/projet_python_git_linux_4M/issues/6) | Rendements, base 100, écarts et tests dans `src/analytics/` et `tests/` | `OxR0n` | `matthieulbb` | T4 | L’exemple chiffré passe. Le premier rendement reste vide et une fenêtre trop courte est gérée |
| [T7 · M3 (#7)](https://github.com/matthcab/projet_python_git_linux_4M/issues/7) | Page Dash dans `src/app/` | `matthieulbb` | `mathieucaronn` | T4, T6 | Trois courbes, unités visibles et résultats conformes à l’exemple |
| [T8 · M3 (#8)](https://github.com/matthcab/projet_python_git_linux_4M/issues/8) | Connexion de Dash aux données, choix de période et mode démo | `matthieulbb` | `matthcab` | T5, T7 | Le sélecteur met les résultats à jour, les erreurs sont visibles et le mode fictif est indiqué |
| [T9 · M4 (#9)](https://github.com/matthcab/projet_python_git_linux_4M/issues/9) | Vérifier le projet avant le rendu. Mayeul vérifie la CI et Matthieu Lacoste teste le lancement sous Linux | `OxR0n` | `matthcab` | T8, T3 | La CI est verte, le dashboard démarre depuis un clone neuf et la version de remise est identifiée |

Une fois le format des données défini en T4, on peut avancer sur les données, les calculs et la page Dash en parallèle à partir des mêmes exemples. On ouvre les Issues avant de coder. Pour chaque Issue, on crée une branche depuis `main` à jour, puis une PR qui explique le changement et comment le tester. Une autre personne relit la PR. On fusionne après la revue et quand les contrôles sont au vert.

## 5. Lancement sous Linux et remise

On prévoit d’utiliser **Python 3.12**. Les commandes ci-dessous sont celles qu’on veut vérifier depuis un clone neuf et reprendre dans le README. Le script de lancement fera partie du lot de Matthieu Lacoste et utilisera le point d’entrée fourni par Matthieu Labbé.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./scripts/run.sh --demo
```

Le mode démo doit démarrer avec les données fictives sans accès à Yahoo Finance. Après avoir arrêté la démo avec Ctrl+C, on testera aussi `./scripts/run.sh` avec les données Yahoo Finance. Le README indiquera l’adresse locale du dashboard et les limites connues des données.

Les vérifications locales et en CI prévues sont `ruff check .`, `ruff format --check .` et `python -m pytest -q`. Les tests utilisent des données locales pour rester reproductibles.

