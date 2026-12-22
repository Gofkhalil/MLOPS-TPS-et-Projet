from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
deck = json.loads((ROOT / "presentation/deck_content.json").read_text(encoding="utf-8"))

out = [
    "# Script de soutenance — FundFlow AI",
    "",
    "Projet MLOps · Rafik Mohamed Khalil et Ilias Farah · Année universitaire 2026–2027",
    "",
    "> Les notes ci-dessous sont aussi intégrées aux notes du présentateur dans le diaporama. "
    "Les chiffres proviennent des rapports du dépôt; les scores restent expérimentaux.",
    "",
    "## Trame et notes slide par slide",
]
for index, slide in enumerate(deck["slides"], start=1):
    out.extend(["", f"### {index}. {slide['title']}", ""])
    if slide.get("points"):
        out.extend(f"- {point}" for point in slide["points"])
        out.append("")
    out.append(slide["notes"])

out.extend(
    [
        "",
        "## Questions probables du jury et réponses",
        "",
        "### Pourquoi utiliser DVC avec Git ?",
        "Git versionne le code et les configurations textuelles; DVC suit les grands fichiers de données et les sorties par empreintes, sans gonfler l’historique Git.",
        "",
        "### Quelle différence entre DVC et Prefect ?",
        "DVC relie les fichiers, paramètres, sorties et dépendances d’un pipeline reproductible. Prefect orchestre un processus Python, ses états, ses tâches et ses reprises.",
        "",
        "### Quelle différence entre MLflow et FLAML ?",
        "FLAML explore des configurations de modèles avec un budget. MLflow enregistre les essais, artefacts, métriques et versions candidates.",
        "",
        "### Pourquoi utiliser Orange ?",
        "Orange donne une représentation low-code en widgets pour inspecter données et enchaînements. Il complète les scripts reproductibles; il ne les remplace pas.",
        "",
        "### Pourquoi SHAP et LIME ? Quelle différence ?",
        "SHAP répartit la différence entre une référence et une prédiction selon des valeurs de Shapley. LIME ajuste un substitut local dans le voisinage d’un cas. Les deux expliquent le comportement du modèle, sans démontrer une cause; ici, LIME a une fidélité faible.",
        "",
        "### Pourquoi Kubernetes ? Quelle différence avec Docker ?",
        "Docker construit et exécute des conteneurs. Kubernetes orchestre des pods, réplications, services et probes. Le cluster FundFlow est une démonstration locale kind, pas une production.",
        "",
        "### Quelle différence entre Prefect et Kubernetes ?",
        "Prefect orchestre les étapes métier du pipeline; Kubernetes gère l’exécution et la disponibilité des conteneurs à l’échelle du cluster.",
        "",
        "### Pourquoi FastAPI et Django ensemble ?",
        "FastAPI expose le contrat d’inférence et ses contrôles d’entrée. Django gère les pages web, les sessions et les permissions analyste/admin.",
        "",
        "### Comment le modèle est-il versionné ?",
        "Les runs et artefacts sont tracés dans MLflow; les modèles retenus ont des versions candidates et l’alias candidate. La promotion en production reste humaine.",
        "",
        "### Comment éviter le Data Leakage ?",
        "Les variables proviennent de l’observation et de son historique passé. Les données sont séparées dans l’ordre chronologique; 2026 reste un holdout indépendant sans réglage.",
        "",
        "### Comment automatiser le réentraînement ?",
        "Le flow Prefect relie collecte, préparation, entraînement, gate, évaluation et tracking. Une planification permanente et une promotion automatique ne sont pas configurées; il faut d’abord une revue humaine.",
        "",
        "### Comment sécuriser l’application ?",
        "La clé API est côté serveur; l’API renvoie 401 sans clé; Django protège les routes MLOps par rôle. Les tests confirment analyste bloqué et administrateur autorisé. Rate limiting et HTTPS de production restent à traiter.",
        "",
        "### Comment détecter le Data Drift ?",
        "Le rapport calcule le PSI entre le train et les 365 derniers jours. Les valeurs élevées sont des signaux à diagnostiquer avant de modifier ou réentraîner le modèle.",
        "",
        "### Pourquoi une séparation temporelle ?",
        "Une validation aléatoire mélangerait le passé et le futur et donnerait un test moins représentatif de l’usage sur une future publication.",
        "",
        "### Le modèle fournit-il une recommandation d’investissement ?",
        "Non. Les sorties sont expérimentales, les probabilités ne sont pas calibrées et les scores signalent seulement des éléments à examiner.",
        "",
        "## Sources de référence",
        "",
        "- AMMC, publications OPCVM diffusées sur data.gov.ma; manifeste avec empreintes SHA-256.",
        "- `reports/test_metrics.json`, `reports/quality_gate.json`, `reports/monitoring.json`.",
        "- `reports/permutation_importance.json`, `reports/shap_local.json`, `reports/lime_local.json`.",
        "- `docs/TP_COVERAGE.md`, `docs/TEST_REPORT.md`, `PROGRESS.md`.",
        "- Support pédagogique `MLOps_TP_01_a_11.pdf` (127 pages).",
        "",
    ]
)
(ROOT / "docs/SOUTENANCE_SCRIPT.md").write_text("\n".join(out), encoding="utf-8")
print(f"{len(deck['slides'])} slides: notes et questions écrites dans docs/SOUTENANCE_SCRIPT.md")
