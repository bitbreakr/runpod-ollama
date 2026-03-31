[![Runpod](https://api.runpod.io/badge/bitbreakr/runpod-ollama)](https://console.runpod.io/hub/bitbreakr/runpod-ollama)

# runpod-ollama

Minimal RunPod serverless worker for Ollama. Passes the full request body to Ollama without filtering — supports `tools`, `tool_choice`, `think`, and any other Ollama parameter out of the box.

**Why this exists:** most existing RunPod Ollama workers filter or transform the request body, which breaks tool calling and other advanced features. This worker does not.

## Prerequisites

- Docker
- A [Docker Hub](https://hub.docker.com) account
- A [RunPod](https://runpod.io) account with a Network Volume

## Build & Push

```bash
docker login -u YOUR_DOCKERHUB_USERNAME

docker build -t YOUR_DOCKERHUB_USERNAME/runpod-ollama:latest .

docker push YOUR_DOCKERHUB_USERNAME/runpod-ollama:latest
```

## RunPod Setup

1. Create a **Network Volume** (recommended: 50GB+) — models are stored here and persist across cold starts
2. Create a **Serverless Endpoint** with:

| Field | Value |
|---|---|
| Container image | `YOUR_DOCKERHUB_USERNAME/runpod-ollama:latest` |
| Environment variable | `MODEL=qwen3.5:latest` |
| Network Volume mount | `/runpod-volume` |

The model is downloaded once on first start and reused on subsequent cold starts from the Network Volume.

## Request Format

```json
{
  "input": {
    "route": "/v1/chat/completions",
    "model": "qwen3.5:latest",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello"}
    ],
    "tools": [...],
    "tool_choice": "auto",
    "think": false
  }
}
```

`route` selects the Ollama endpoint. Everything else is forwarded as-is.

## Supported Routes

| Route | Description |
|---|---|
| `/v1/chat/completions` | OpenAI-compatible chat (default) |
| `/v1/completions` | OpenAI-compatible text completion |
| `/api/chat` | Ollama native chat |
| `/api/generate` | Ollama native generation |
| `/v1/models` | List loaded models |
