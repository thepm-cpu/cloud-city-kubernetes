# Cloud City on Kubernetes

A small Flask app on a local Kubernetes cluster. It replaces lost pods, updates step by step, and adds pods under load. Every push is tested on a fresh cluster.

```mermaid
flowchart LR
    V[Request] --> S[Service] --> P[2 to 10 pods]
    D[Deployment] -- keeps running --> P
    H[Autoscaler] -- sets pod count --> D
    C[ConfigMap and Secret] -- settings --> P
```

## What I tested

| Test | Result |
|---|---|
| Deleted a pod | A new one replaced it, same address |
| Released a version that does not exist | 4 old pods kept serving, 10 of 10 requests worked |
| Rolled back | One command |
| Put the app under constant load | 2 to 10 pods in about 45 seconds |

## Run it

You need Docker, kind and kubectl.

```bash
docker build -t cloud-city-app:v3 .
kind create cluster --name cloud-city
kind load docker-image cloud-city-app:v3 --name cloud-city
kubectl create secret generic cloud-city-db --from-literal=DATABASE_PASSWORD="$(openssl rand -hex 12)"
kubectl apply -f k8s/
kubectl rollout status deployment/cloud-city-app
bash test.sh
```

Autoscaling also needs metrics-server.

## Known limits

- Runs on one local node, not in the cloud.
- The database settings are wired in, but no database is connected yet.
- `/metrics` returns fixed sample numbers.

## What I learned

- I deleted a single pod and it never came back, why? because each pods is created with a unique end tag
- I releoded v99 and users noticed nothing because, the kubernetes services ensures that the all users are directed to one address so the available pods serve the users
- I put heavy load on the app and it stopped at 10 pods, because the max amount of pods i allowed to be deployed is 10.