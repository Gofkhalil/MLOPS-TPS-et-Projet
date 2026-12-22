# TP6 - Comparaison des modeles AutoML

| Critere | Manuel TP3 | H2O AutoML | FLAML |
|---|---|---|---|
| F1 test | A relever | A relever | A relever |
| Modele | Random Forest | Stacked Ensemble | A relever |
| Latence mediane | A relever | A relever | A relever |
| P95 | A relever | A relever | A relever |
| Taille du modele | A relever | A relever | A relever |
| Dependances | Python | Python + Java + H2O | Python |
| Explicabilite | Importances des variables | Ensemble plus complexe | Selon le modele retenu |

## Observations

1. Comparer les scores F1 des trois modeles.
2. Comparer les latences medianes et P95.
3. Expliquer les dependances de H2O.
4. Identifier le meilleur choix pour le deploiement.
5. Expliquer les limites d'explicabilite des ensembles.
