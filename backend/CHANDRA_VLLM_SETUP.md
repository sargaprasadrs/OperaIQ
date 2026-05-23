Chandra vLLM setup

This document explains how to enable a local vLLM server for use with Chandra OCR in OperaIQ.

Why:
- Running vLLM locally provides a fast, private inference backend that Chandra can call (`CHANDRA_METHOD=vllm`).

Prerequisites:
- A machine with a supported NVIDIA GPU (recommended) or a CPU-only fallback (slow).
- Enough disk space for model checkpoints (varies by model; 7B ≈ 7-10GB, 13B ≈ 20-40GB, larger models much more).
- Docker + Docker Compose installed.

Quick enable (commented docker-compose snippet):
- Open `docker-compose.yml` and find the commented `vllm` service block added by the developer. Remove the leading `# ` for the `vllm` block to enable it.
- Set `VLLM_MODEL_PATH` in `backend/.env` to the absolute path where your model files live (on host), e.g. `VLLM_MODEL_PATH=/home/user/models/mistral-7b`.
- Ensure the host model directory contains a valid HF model (either full checkpoint or a local cloned HF repo).
- Start the service:

```powershell
# from repository root
docker compose up -d vllm
```

- The vLLM service exposes port `8080` by default. Confirm by visiting `http://localhost:8080/` or checking logs:

```powershell
docker compose logs -f vllm
```

Configuring OperaIQ to use vLLM:
- In `backend/.env`, set:

```
OCR_ENGINE=chandra
CHANDRA_METHOD=vllm
VLLM_API_BASE=http://vllm:8080
```

- Then restart the backend (or rebuild the container):

```powershell
# rebuild backend to pick up env changes (if running in containers)
docker compose up -d --build backend
```

Notes and alternatives:
- If you don't have a GPU or prefer not to run vLLM locally, use `CHANDRA_METHOD=hf` (the default). This uses Hugging Face or other hosted APIs and requires an API key.
- The commented `vllm` block in `docker-compose.yml` is intentionally inactive to avoid breaking setups that don't have GPU or model files.
- If you'd like, I can enable and test the vLLM service directly in `docker-compose.yml` (uncomment and set up a model path), but you'll need to provide or download a model into `VLLM_MODEL_PATH`.

Troubleshooting:
- If vLLM container fails with missing GPU drivers, ensure the host has NVIDIA drivers and the Docker daemon has GPU support (`nvidia-docker2`) and that `--gpus all` is allowed.
- For CPU-only runs, vLLM can still run but is slower and may require additional flags; consult vLLM docs for CPU-mode flags.

Contact me if you want me to:
- Uncomment and fully enable the vLLM service in `docker-compose.yml` and set up a model download step.
- Add an automated container build that pulls a specific model at startup (requires large downloads and time).