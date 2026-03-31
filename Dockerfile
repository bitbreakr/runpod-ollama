FROM nvidia/cuda:12.4.1-base-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV OLLAMA_MODELS=/runpod-volume/.ollama/models

# ── Dépendances système ───────────────────────────────────────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl python3 python3-pip ca-certificates zstd \
    && rm -rf /var/lib/apt/lists/*

# ── Ollama ────────────────────────────────────────────────────────────────────
RUN curl -fsSL https://ollama.com/install.sh | sh

# ── Python ────────────────────────────────────────────────────────────────────
RUN pip3 install --no-cache-dir runpod httpx

# ── Handler ───────────────────────────────────────────────────────────────────
COPY handler.py /handler.py

CMD ["python3", "/handler.py"]
