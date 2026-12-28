# Cow wisdom web server

## Prerequisites

```
sudo apt install fortune-mod cowsay -y
```

## How to use?

1. Run `./wisecow.sh`
2. Point the browser to server port (default 4499)

## What to expect?
![wisecow](https://github.com/nyrahul/wisecow/assets/9133227/8d6bfde3-4a5a-480e-8d55-3fef60300d98)

## Run locally
```bash
docker build -t wisecow .
docker run --rm -p 4499:4499 wisecow
curl http://localhost:4499
```

## Deploy to Kubernetes
Requires a cluster with an NGINX ingress controller.
```bash
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout ~/wisecow.key -out ~/wisecow.crt \
  -subj "/CN=wisecow.local" -addext "subjectAltName=DNS:wisecow.local"
kubectl create secret tls wisecow-tls --key ~/wisecow.key --cert ~/wisecow.crt
kubectl apply -f k8s/
```

## Test TLS
```bash
curl -kv --resolve wisecow.local:443:INGRESS_IP https://wisecow.local
```
The certificate is self-signed, so `-k` is needed. The private key is not
stored in this repo.

## CI/CD
Every push to `main`:
1. Builds the image and pushes it to GHCR, tagged `latest` and the commit SHA.
2. Creates a temporary kind cluster, deploys that image and tests it.

## Design notes
- CD targets a temporary kind cluster because GitHub-hosted runners cannot
  reach a private cluster, and a self-hosted runner on a public repo is a
  security risk.
- TLS was tested separately on a three-node kubeadm cluster. TLS ends at the
  ingress; traffic from there to the pod is HTTP.
- The container runs as a non-root user.
