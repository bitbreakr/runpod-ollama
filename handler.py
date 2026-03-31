import os
import runpod
import httpx
import subprocess
import time
import sys

OLLAMA_BASE = "http://localhost:11434"
MODEL = os.environ.get("MODEL", "qwen3.5:latest")

# ── Démarrage d'Ollama ────────────────────────────────────────────────────────

subprocess.Popen(
    ["ollama", "serve"],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
)

deadline = time.time() + 60
while time.time() < deadline:
    try:
        httpx.get(f"{OLLAMA_BASE}/api/tags", timeout=2)
        break
    except Exception:
        time.sleep(1)
else:
    print("ERROR: Ollama failed to start", file=sys.stderr, flush=True)
    sys.exit(1)

# ── Pull + pré-chargement en VRAM ─────────────────────────────────────────────
# ollama pull est un no-op si le modèle est déjà sur le Network Volume

print(f"Pulling {MODEL}...", flush=True)
subprocess.run(["ollama", "pull", MODEL], check=True)

print(f"Warming up {MODEL}...", flush=True)
httpx.post(
    f"{OLLAMA_BASE}/api/generate",
    json={"model": MODEL, "prompt": "", "keep_alive": -1},
    timeout=120,
)
print("Ready", flush=True)

# ── Handler ───────────────────────────────────────────────────────────────────

async def handler(job):
    job_input = dict(job["input"])
    route  = job_input.pop("route",   "/v1/chat/completions")
    method = job_input.pop("method",  "POST").upper()

    async with httpx.AsyncClient(timeout=180.0) as client:
        if method == "GET":
            resp = await client.get(f"{OLLAMA_BASE}{route}")
        else:
            resp = await client.post(f"{OLLAMA_BASE}{route}", json=job_input)
        if resp.status_code != 200:
            raise Exception(f"HTTP {resp.status_code}: {resp.text}")
        return resp.json()

runpod.serverless.start({"handler": handler})
