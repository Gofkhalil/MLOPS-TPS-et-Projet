# Méthodologie ML

Les observations sont agrégées par catégorie OPCVM. Les publications réellement disponibles déterminent le calendrier. La cible J+7 est jointe à la date exacte; aucun label n'est synthétisé pour une date absente. Les bornes initiales figurent dans `params.yaml`. Une ligne n'appartient à une partition que si sa date d'observation et sa date cible sont dans cette même partition.

`fundflow.ml.run` matérialise les partitions chronologiques et lance des baselines de régression Ridge, Random Forest et HistGradientBoosting, ainsi que des classifieurs. Les pipelines apprennent la médiane d'imputation uniquement à partir du train. Le quantile de risque est calculé uniquement sur les cibles train de chaque catégorie. Le test 2026 est préservé et n'est pas utilisé pour choisir le modèle; `fundflow.ml.evaluate_test` choisit les candidats selon validation puis calcule une seule fois les mesures du test.

Les résultats de validation ne sont pas une garantie hors-échantillon. Une évaluation prospective exige des publications postérieures, qui ne sont pas encore disponibles dans la fenêtre collectée.
