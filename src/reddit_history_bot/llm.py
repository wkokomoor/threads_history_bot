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

    def generate_fact_check_prompt(self, thread_title: str, thread_body: str, account_tone: str = "friendly") -> str:
        """
        Generate a fact-checking prompt for a Reddit thread.
        
        Args:
            thread_title: The title of the Reddit thread
            thread_body: The body/selftext of the Reddit thread
            account_tone: The personality tone for the comment (e.g., 'friendly', 'professional')
        
        Returns:
            A prompt string for the LLM to generate a fact-checking comment
        """
        prompt = f"""You are a helpful Reddit commenter with expertise to fact-check posts.

Thread Title: {thread_title}

Thread Body:
{thread_body}

Your task:
1. Review the information presented in this thread
2. Identify any claims that should be verified
3. Provide a {account_tone} comment that fact-checks the main claims
4. Be constructive and respectful - add value to the discussion
5. Keep the comment concise and readable for a Reddit audience
6. Do NOT be argumentative; instead focus on providing accurate information

Please write a fact-checking comment for this thread:"""
        return prompt

