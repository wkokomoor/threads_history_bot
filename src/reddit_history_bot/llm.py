from typing import Dict, Any
import os
import httpx
import json


class OllamaClient:
    def __init__(self, host: str | None = None):
        # Allow override via env var OLLAMA_HOST, otherwise fall back to provided host or localhost
        env_host = os.environ.get("OLLAMA_HOST")
        if env_host:
            self.host = env_host.rstrip("/")
        else:
            self.host = (host or "http://localhost:11434").rstrip("/")

    def generate(self, model: str, prompt: str, params: Dict[str, Any] = None) -> str:
        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,  # Request non-streaming response
        }
        if params:
            payload.update(params)

        url = f"{self.host}/api/generate"
        with httpx.Client(timeout=120.0) as client:
            r = client.post(url, json=payload)
            r.raise_for_status()
            data = r.json()

        # Extract text from the response
        if isinstance(data, dict) and "response" in data:
            return data["response"]
        # fallback: return raw json
        return str(data)
