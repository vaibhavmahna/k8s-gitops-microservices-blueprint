# ☸️ Kubernetes GitOps Microservices Blueprint

[![CI](https://img.shields.io/github/actions/workflow/status/vaibhavmahna/k8s-gitops-microservices-blueprint/ci.yml?style=flat-square&label=CI)](https://github.com/vaibhavmahna/k8s-gitops-microservices-blueprint/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

A reference setup for running a small service on Kubernetes the safe way: packaged with Helm, delivered by Argo CD, locked down by default and deployed to a real cluster on every change.

## What it shows

| Area | How |
| --- | --- |
| GitOps delivery | Argo CD `Application` with automated sync, prune and self-heal |
| Packaging | Parameterized Helm chart |
| Network security | Default-deny `NetworkPolicy`, with only the required paths opened |
| Container hardening | Non-root, read-only root filesystem, no privilege escalation, all capabilities dropped |
| Scaling | Horizontal Pod Autoscaler on CPU and memory |
| Observability | `/metrics` endpoint and an optional Prometheus `ServiceMonitor` |
| Proof it works | CI builds the image, deploys the stack to a kind cluster and smoke tests it |

## Architecture

```mermaid
flowchart LR
    Git[Git repository] -->|sync| Argo[Argo CD]
    Argo --> K8s
    User[Client] -->|TLS| Ingress[NGINX Ingress]
    subgraph K8s[Namespace: app-production]
        Ingress --> Svc[Service] --> App[API pods + HPA]
        App --> Redis[(Redis)]
        App --> PG[(PostgreSQL)]
    end
    Prom[Prometheus] -.->|scrape /metrics| App
```

The sample API does not query Redis or PostgreSQL yet. They are included to show stateful workloads and the network rules around them.

## Run it locally

Needs Docker, [kind](https://kind.sigs.k8s.io), kubectl and Helm.

```bash
kind create cluster
docker build -t ghcr.io/vaibhavmahna/microservice-api:v1.0.0 ./docker
kind load docker-image ghcr.io/vaibhavmahna/microservice-api:v1.0.0

kubectl apply -f manifests/namespace.yaml
kubectl -n app-production create secret generic postgres-credentials \
  --from-literal=password="$(openssl rand -base64 24)"
kubectl apply -f manifests/
helm install microservice-app charts/microservice-app -n app-production

kubectl -n app-production port-forward svc/microservice-app 8080:80
curl http://localhost:8080/health
```

## Deploy with Argo CD

On a cluster with Argo CD installed, apply the namespace, secret and manifests above, then:

```bash
kubectl apply -f argocd/application.yaml
```

The image must be in a registry your cluster can pull from. Set `image.repository` in `values.yaml`.

## Optional components

- **Ingress and TLS:** needs ingress-nginx and cert-manager with a `letsencrypt-prod` issuer.
- **Metrics:** set `serviceMonitor.enabled=true` when the Prometheus Operator is installed.
- **Autoscaling:** needs metrics-server.

## Layout

```
argocd/       Argo CD Application
charts/       Helm chart for the API
docker/       Sample Flask API and Dockerfile
manifests/    Namespace, default-deny policy, Redis and PostgreSQL
```

## Author

[Vaibhav Mahna](https://github.com/vaibhavmahna), Senior Cloud Infrastructure & DevSecOps Engineer. MIT licensed.
