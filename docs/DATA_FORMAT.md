# Format des données

Toutes les parties du projet (données, calculs, dashboard) utilisent le même format : un CSV avec une ligne par séance.

```csv
date,BNP.PA,GLE.PA,^FCHI
2026-01-02,50.00,40.00,8000.00
```

| Colonne | Contenu | Unité |
|---|---|---|
| `date` | Date de la séance à Paris, au format `AAAA-MM-JJ` | |
| `BNP.PA` | Clôture `Close` de BNP Paribas | euros |
| `GLE.PA` | Clôture `Close` de Société Générale | euros |
| `^FCHI` | Clôture du CAC 40 | points |

- Les colonnes sont toujours dans cet ordre.
- Une valeur absente est une case vide. Elle devient `NaN` au chargement.
- Les week-ends et jours fériés n'ont pas de ligne.

En Python, `load_prices()` dans `src/data/data_format.py` lit ce fichier. Il renvoie un DataFrame avec la date en index et une colonne par ticker. Il lève une erreur si les colonnes ne sont pas les bonnes.

## Jeux d'exemple

Les jeux d'exemple sont dans `tests/fixtures/`. Ils contiennent des données fictives.

| Fichier | Cas |
|---|---|
| `complete.csv` | Trois séries complètes sur 4 séances. Les prix de départ et d'arrivée sont ceux de l'exemple du cadrage : BNP 50 → 55, Société Générale 40 → 38, CAC 40 8 000 → 8 160. |
| `missing_date.csv` | Les mêmes données, mais il manque la clôture de Société Générale le 5 janvier. |
| `empty.csv` | Seulement l'en-tête, aucune donnée. |

Le notebook `notebooks/data_format.ipynb` montre le chargement des trois jeux.
