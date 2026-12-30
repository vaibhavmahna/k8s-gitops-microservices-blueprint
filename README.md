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

## See it running

Captured by the [GitOps demo workflow](.github/workflows/gitops-demo.yml), which installs Argo CD in a throwaway kind cluster and syncs this repo (ingress is turned off there).

![Argo CD showing the application Synced and Healthy](docs/screenshots/argocd-sync.png)

```console
$ kubectl -n app-production get pods
NAME                                      READY   STATUS    RESTARTS   AGE
microservices-app-prod-75976df544-5vx6h   1/1     Running   0          63s
microservices-app-prod-75976df544-8xsxf   1/1     Running   0          48s
postgres-0                                1/1     Running   0          111s
redis-0                                   1/1     Running   0          111s
```

## Run it locally

Needs Docker, [kind](https://kind.sigs.k8s.io), kubectl and Helm.

```bash
kind create cluster
docker build -t ghcr.io/vaibhavmahna/gitops-blueprint-api:v1.0.0 ./docker
kind load docker-image ghcr.io/vaibhavmahna/gitops-blueprint-api:v1.0.0

kubectl apply -f manifests/namespace.yaml
kubectl -n app-production create secret generic postgres-credentials \
  --from-literal=password="$(openssl rand -base64 24)"
kubectl apply -f manifests/
helm install microservice-app charts/microservice-app -n app-production

kubectl -n app-production port-forward svc/microservice-app 8080:80
curl http://localhost:8080/health
```

## Deploy with Argo CD

### What Argo CD manages, and what you apply by hand

| Resource | Managed by | Changes reach the cluster |
| --- | --- | --- |
| API Deployment, Service, Ingress, HPA, its NetworkPolicy, ServiceMonitor (`charts/`) | **Argo CD (GitOps)** | Automatically after a merge; manual edits are reverted |
| Namespace, default-deny policy, Redis, PostgreSQL (`manifests/`) | **You, with `kubectl apply`** | Only when you apply them again |
| `postgres-credentials` Secret | **You, with `kubectl create`** | Never stored in Git |
| Argo CD `Application` (`argocd/`) | **You, once** | Re-apply after editing it |

On a cluster with Argo CD installed:

```bash
kubectl apply -f manifests/namespace.yaml
kubectl -n app-production create secret generic postgres-credentials \
  --from-literal=password="$(openssl rand -base64 24)"
kubectl apply -f manifests/
kubectl apply -f argocd/application.yaml
```

The image is `ghcr.io/vaibhavmahna/gitops-blueprint-api:v1.0.0`. To use your own build, set `image.repository` and `image.tag` in `values.yaml`.

## Use your own domain

`api.app.example.com` is a placeholder and will not get a certificate.

1. Point a DNS `A` record for your host at the ingress controller's external IP: `kubectl -n ingress-nginx get svc`.
2. In `charts/microservice-app/values.yaml`, replace the host in **both** places:

```yaml
ingress:
  hosts:
    - host: api.your-domain.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    - secretName: microservice-tls
      hosts:
        - api.your-domain.com
```

3. Commit and merge. Argo CD syncs the change.

No ingress needed? Set `ingress.enabled: false`.

## Prerequisites for optional features

### Certificates (cert-manager)

Needs, in order:

1. [ingress-nginx](https://kubernetes.github.io/ingress-nginx/deploy/) with a public IP
2. [cert-manager](https://cert-manager.io/docs/installation/) installed in the cluster
3. A real domain pointing at that IP, with port 80 open for the Let's Encrypt HTTP-01 check
4. The issuer: edit the email in [`examples/cluster-issuer.yaml`](examples/cluster-issuer.yaml) and apply it

The example also opens the path to cert-manager's solver pod, which the default-deny policy would otherwise block.

### Autoscaling (HPA)

Needs [metrics-server](https://github.com/kubernetes-sigs/metrics-server). Check it with `kubectl top pods -n app-production`. Without it the HPA cannot read CPU or memory and Argo CD reports the app as degraded. The pods' resource `requests` in `values.yaml` are the baseline for the utilization targets. To run a fixed number of replicas instead, set `autoscaling.enabled: false`.

### Metrics (ServiceMonitor)

Install the Prometheus Operator (for example `kube-prometheus-stack`) in the `monitoring` namespace, then set `serviceMonitor.enabled: true`.

## Layout

```
argocd/       Argo CD Application
charts/       Helm chart for the API
docker/       Sample Flask API and Dockerfile
manifests/    Namespace, default-deny policy, Redis and PostgreSQL (applied by hand)
examples/     cert-manager issuer
scripts/      Screenshot capture for the GitOps demo
docs/         Screenshots
```

## Author

[Vaibhav Mahna](https://github.com/vaibhavmahna), Senior Cloud Infrastructure & DevSecOps Engineer. MIT licensed.
