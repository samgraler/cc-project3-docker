# Project 3 - Docker

This repository contains:
- A Python script that reads two text files under `/home/data`, computes word counts + top-3 frequencies, detects the container IP, and writes results to `/home/data/output/result.txt` (and prints it).
- A lightweight `Dockerfile` (Alpine-based) targeting an image size under 200MB.
- A Kubernetes manifest for running **two replicas** using a `Job` (parallelism/completions = 2).

---

## 1) Build the Docker Image

From the repo root:

```bash
docker build -t wordcount:latest .
```

(Optional) check image size:

```bash
docker images wordcount:latest
```

---

## 2) Run the Container

```bash
docker run --rm wordcount:latest
```

The container will:
1. Read `/home/data/IF.txt` and `/home/data/AlwaysRememberUsThisWay.txt`
2. Write `/home/data/output/result.txt`
3. Print the contents of `result.txt` to the console
4. Exit

### Persisting output to your host (optional)

If you want `result.txt` on your machine, mount only the output directory:

```bash
mkdir -p host_output
docker run --rm -v "$(pwd)/host_output:/home/data/output" wordcount:latest
cat host_output/result.txt
```

If you mount all of `/home/data`, make sure your host directory contains BOTH input files.

---

## 3) Save the Image to a Tar File (for submission)

```bash
docker save wordcount:latest -o <YOUR_EMAIL_USERNAME>.tar
```

---

## 4) Kubernetes Extra Credit (2 replicas)

### Apply the Job (runs 2 pods in parallel)

```bash
kubectl apply -f k8s/wordcount-job.yaml
```

Check status:

```bash
kubectl get pods
```

Capture required output:

```bash
kubectl get pods > kube_output.txt
cat kube_output.txt
```

View logs from both pods:

```bash
kubectl logs job/wordcount-job --all-containers=true
```

Cleanup:

```bash
kubectl delete -f k8s/wordcount-job.yaml
```
