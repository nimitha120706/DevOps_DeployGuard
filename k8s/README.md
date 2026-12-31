# Kubernetes manifests (supplement to Helm)

Primary deployment path: **`helm/deployguard/`** (chart with probes, PVC, NodePort **30080**).

This folder holds a **namespace** stub for teams that want raw YAML alongside Helm.

```powershell
kubectl apply -f k8s/namespace.yaml
helm upgrade --install civictrack .\helm\deployguard -n deployguard `
  --set image.pullPolicy=Never `
  --set image.repository=civictrack `
  --set image.tag=2.0.0
```

No hardcoded pod IPs — traffic uses the Service / NodePort only.