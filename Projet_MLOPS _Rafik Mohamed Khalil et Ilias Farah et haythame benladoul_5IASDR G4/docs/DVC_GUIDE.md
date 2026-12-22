# DVC

Le dépôt est initialisé avec DVC et un remote fichier local défini hors dépôt (`D:\projects\MLOPS-dvc-cache`). Les étapes `prepare`, `train`, `evaluate` apparaissent dans `dvc.yaml`; paramètres dans `params.yaml`. Utiliser `dvc repro`, `dvc dag`, `dvc status`, `dvc push` et `dvc pull`. Le remote n'est pas poussé vers le cloud.

Sous Windows, les commandes de pipeline appellent explicitement `py -3.12`; le premier essai avec `python` utilisait Python 3.13 et n'a lu que les fichiers XLSX. Cette divergence a été corrigée puis le pipeline complet a été rejoué avec 560/560 classeurs reconnus.
