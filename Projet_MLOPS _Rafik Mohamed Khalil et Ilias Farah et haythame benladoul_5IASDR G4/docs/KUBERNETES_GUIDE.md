# Kubernetes local

Le manifeste `k8s/api-deployment.yaml` définit deux pods, un service interne, un rolling update sans indisponibilité déclarée, des limites CPU/mémoire et probes. Il attend l'image `fundflow-api:local` et un secret `fundflow-api-auth`.

Après installer kind/kubectl, définir `FUNDFLOW_API_KEY`, exécuter `scripts/10_deploy_kubernetes.ps1`, puis `kubectl port-forward service/fundflow-api 8000:8000`. La montée à quatre réplicas, suppression de pod, déploiement défaillant et rollback doivent être exécutés avant de déclarer la démonstration Kubernetes terminée.
