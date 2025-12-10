#!/usr/bin/env bash
set -euo pipefail

# Entry point for Ollama container: start the server, then pull configured model.
# Environment variables:
#  - OLLAMA_MODEL (default: llama-3.2-3b)
# The base image is expected to include the `ollama` CLI.

MODEL=${OLLAMA_MODEL:-llama3.2:3b}

# Start Ollama server in the background
echo "[entrypoint] starting ollama serve"
ollama serve &
OLLAMA_PID=$!

# Wait for Ollama to be ready (polling)
echo "[entrypoint] waiting for ollama server to be ready..."
for i in {1..60}; do
  if ollama info "$MODEL" >/dev/null 2>&1; then
    echo "[entrypoint] model $MODEL already available"
    wait $OLLAMA_PID
    exit 0
  fi
  sleep 1
done

# Server is up; now pull the model
echo "[entrypoint] provisioning Ollama model: $MODEL"
if ! ollama pull "$MODEL"; then
  echo "[entrypoint] warning: ollama pull failed for $MODEL" >&2
fi

# Keep server running
wait $OLLAMA_PID
