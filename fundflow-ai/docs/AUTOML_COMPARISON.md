# Comparaison manuel / AutoML / Orange

La référence manuelle est Scikit-learn chronologique (`reports/validation_metrics.json`). FLAML teste des estimateurs et réglages sous budgets 5, 15 et 30 secondes; l'évaluation finale se fait sur la validation 2024–2025 et ne touche pas au test 2026. FLAML ne peut être considéré comme testé tant que `py -3.12 -m fundflow.ml.automl` n'a pas produit `reports/flaml_leaderboard.json`.

Orange fournit l'exploration visuelle et des workflows auditables; il ne remplace pas le split temporel calculé par le pipeline. La comparaison finale doit utiliser métrique, temps, empreinte, latence, explicabilité, facilité, reproductibilité et intégration. Le choix d'Orange plutôt que KNIME respecte la demande.
