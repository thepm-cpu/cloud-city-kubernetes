# Cloud City on Kubernetes

A small Flask app on a local Kubernetes cluster. It replaces lost pods, updates step by step, and adds pods under load. Every push is tested on a fresh cluster.

```mermaid
flowchart LR
    V[Request] --> S[Service] --> P[2 to 10 pods]
    D[Deployment] -- keeps running --> P
    H[Autoscaler] -- sets pod count --> D
    C[ConfigMap and Secret] -- settings --> P
    P --> DB[(Postgres)] --> PV[Persistent volume]
```

## What I tested

| Test | Result |
|---|---|
| Deleted a pod | A new one replaced it, same address |
| Released a version that does not exist | 4 old pods kept serving, 10 of 10 requests worked |
| Rolled back | One command |
| Deleted every pod, including the database | The visit count carried on from 6 to 7 |
| Put the app under constant load | 2 to 10 pods in about 45 seconds |

## Run it

You need Docker, kind and kubectl.

```bash
docker build -t cloud-city-app:v4 .
kind create cluster --name cloud-city
kind load docker-image cloud-city-app:v4 --name cloud-city
kubectl create secret generic cloud-city-db --from-literal=DATABASE_PASSWORD="$(openssl rand -hex 12)"
kubectl apply -f k8s/
kubectl rollout status statefulset/cloud-city-db
kubectl rollout status deployment/cloud-city-app
bash test.sh
bash visits.sh
```

Autoscaling also needs metrics-server.

## Known limits

- Runs on one local node, not in the cloud.
- One database copy, with no backup yet.
- `/metrics` returns fixed sample numbers.

## What I learned

- I deleted a bare pod and it never came back, because nothing was told to keep it running. With a Deployment, a new pod replaced it.
- I released a version that did not exist. Users noticed nothing, because the Deployment kept 4 old pods running and the Service sent requests only to them.
- Under heavy load, the app stopped at 10 pods while still about 95% busy, because 10 was the limit I set. A limit controls cost, but if it is too low, the app stays slow.
- The visit count survived when every pod died, because the data was in a persistent volume outside the pods. If the volume itself is lost, only a backup can save the data.