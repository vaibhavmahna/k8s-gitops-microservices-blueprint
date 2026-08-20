# ☸️ Kubernetes GitOps Microservices Architecture Blueprint

[![CI](https://img.shields.io/github/actions/workflow/status/vaibhavmahna/k8s-gitops-microservices-blueprint/ci.yml?style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/vaibhavmahna/k8s-gitops-microservices-blueprint/actions/workflows/ci.yml)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.30+-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)](https://kubernetes.io)
[![ArgoCD](https://img.shields.io/badge/ArgoCD-GitOps-EF7B4D?style=for-the-badge&logo=argo&logoColor=white)](https://argoproj.github.io/cd/)
[![Helm](https://img.shields.io/badge/Helm_v3-0F1689?style=for-the-badge&logo=helm&logoColor=white)](https://helm.sh)
[![Nginx Ingress](https://img.shields.io/badge/Nginx_Ingress-009639?style=for-the-badge&logo=nginx&logoColor=white)](https://kubernetes.github.io/ingress-nginx/)
[![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?style=for-the-badge&logo=prometheus&logoColor=white)](https://prometheus.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

A production-grade, environment-agnostic **Kubernetes GitOps Reference Architecture** demonstrating microservices orchestration, continuous delivery with **ArgoCD**, **Helm v3** packaging, zero-trust **NetworkPolicies**, **Horizontal Pod Autoscaling (HPA)**, and **Prometheus** observability.

---

## 🎯 Architecture Diagram

```mermaid
flowchart TD
    subgraph External_Traffic
        User[Client / Browser] --> Ingress[Nginx Ingress Controller]
    end

    subgraph Kubernetes_Cluster [Production Namespace: app-production]
        Ingress -->|TLS Termination / Path Routing| Service[App ClusterIP Service]
        Service --> Pod1[App Pod 1]
        Service --> Pod2[App Pod 2]
        Service --> PodN[App Pod N]

        HPA[Horizontal Pod Autoscaler] -.->|Monitor CPU/Memory| Pod1

        Pod1 -->|NetworkPolicy Guarded| Redis[(Redis Cache StatefulSet)]
        Pod1 -->|NetworkPolicy Guarded| Postgres[(PostgreSQL DB StatefulSet)]
        
        ServiceMonitor[Prometheus ServiceMonitor] -.->|Scrape Metrics /metrics| Pod1
    end

    subgraph GitOps_Control_Plane
        GitRepo[GitHub Repository] -->|Continuous Reconciliation| ArgoCD[ArgoCD GitOps Controller]
        ArgoCD -->|Sync State| Kubernetes_Cluster
    end
```

---

## ✨ Enterprise Features & Best Practices

- 🔄 **GitOps Continuous Delivery**: Fully automated cluster reconciliation managed via declarative **ArgoCD** `Application` CRDs.
- 📦 **Helm v3 Packaging**: Reusable, parameterized Helm chart (`charts/microservice-app`) supporting multi-environment (`dev`, `staging`, `prod`) deployments.
- 🔒 **Zero-Trust NetworkPolicies**: Default-deny pod traffic isolation restricting communication strictly between authorized microservices.
- 📈 **Autoscaling & Resilience**: Horizontal Pod Autoscaling (HPA) configured for CPU and Memory metric thresholds (`targetCPUUtilizationPercentage: 70%`).
- 🛡️ **Container Hardening**: Pod Security Context enforcement (`readOnlyRootFilesystem: true`, `runAsNonRoot: true`, `allowPrivilegeEscalation: false`).
- 📊 **Prometheus Observability**: Pre-configured `ServiceMonitor` resources for metric scraping and health monitoring.

---

## 📁 Repository Structure

```
k8s-gitops-microservices-blueprint/
├── README.md                           # Architecture Guide & Deployment Instructions
├── argocd/
│   └── application.yaml                # Declarative ArgoCD Application CRD Manifest
├── charts/
│   └── microservice-app/               # Helm v3 Application Package
│       ├── Chart.yaml                  # Chart Metadata Definition
│       ├── values.yaml                 # Parameterized Default Variables
│       └── templates/                  # Kubernetes Resource Templates
│           ├── deployment.yaml         # Stateless Workload Deployment
│           ├── service.yaml            # ClusterIP Service Routing
│           ├── ingress.yaml            # Nginx Ingress Route Configuration
│           ├── hpa.yaml                # HorizontalPodAutoscaler Configuration
│           ├── networkpolicy.yaml      # Pod Traffic Isolation Rules
│           └── servicemonitor.yaml     # Prometheus Metrics Scraper
├── manifests/                          # Base Infrastructure Workloads
│   ├── namespace.yaml                  # Dedicated Namespace Definition
│   ├── redis-statefulset.yaml          # Redis Caching StatefulSet & Service
│   └── postgres-statefulset.yaml       # PostgreSQL Database StatefulSet & Secret
└── docker/
    ├── Dockerfile                      # Multi-stage Container Image Build
    └── app.py                          # Python/Flask Microservice Application API
```

---

## 🚀 Deployment Guide

### 1. Local Testing (Minikube / Kind / K3s)

Ensure `kubectl` and `helm` are installed and connected to your cluster:

```bash
# Create dedicated namespace
kubectl apply -f manifests/namespace.yaml

# Deploy StatefulSets (Redis & Postgres)
kubectl apply -f manifests/redis-statefulset.yaml
kubectl apply -f manifests/postgres-statefulset.yaml

# Deploy Helm Chart
helm install microservice-app ./charts/microservice-app -n app-production
```

### 2. Verify Application Status

```bash
# Check Pods & Autoscaler
kubectl get pods,hpa,svc -n app-production

# Test Ingress Endpoint
kubectl get ingress -n app-production
```

### 3. Deploy via ArgoCD (GitOps Workflow)

Apply the declarative ArgoCD application manifest:

```bash
kubectl apply -f argocd/application.yaml
```

ArgoCD will continuously reconcile your cluster state with this GitHub repository!

---

## 📜 License
Distributed under the **MIT License**. Free for public and commercial use.
