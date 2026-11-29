# Remaining evidence capture

Run from the repository root in WSL with Docker Desktop and the `rahbar` Minikube profile running. Keep the terminal maximized and capture the complete command plus output with Snipping Tool.

## Evaluation and release gate

```bash
bash scripts/shots/B1.sh eval/results/phase4_offline_evaluation_20261128T153939Z.json
bash scripts/shots/C1.sh eval/results/phase5_baseline.json eval/results/phase5_bad.json
bash scripts/shots/C2.sh eval/results/phase5_baseline.json eval/results/phase5_candidate.json
bash scripts/shots/F3.sh <completed-evaluation-job-name>
```

If `phase5_bad.json` does not exist, create it only from a real deliberately degraded candidate run; do not hand-edit a measured result.

## Kubernetes release evidence

```bash
kubectl -n rahbar get all,pvc,configmap,cronjob,job
kubectl -n rahbar rollout status deployment/api --timeout=10m
kubectl -n rahbar rollout undo deployment/api
kubectl -n rahbar rollout status deployment/api --timeout=10m
kubectl -n rahbar exec deploy/api -- python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:8000/readyz').read().decode())"
```

For F4, edit one threshold in `rahbar-phase5-gate`, rerun the gate Job, and capture both outcomes. For F6, capture the trace after undo and verify its collection and embedding-version fields identify the restored release.

## Coverage

Part E still needs a real implementation and committed result: 40 live queries, coverage before, six new golden questions, coverage after, and a non-zero failure below the documented threshold. Use the existing human-reviewed golden set; do not label synthetic test strings as real user queries.

## Current status

The report body is complete at eight pages. A-F items not listed above are already represented by saved evidence or committed JSON. No screenshot should be marked complete until the corresponding command has run on the cluster.
