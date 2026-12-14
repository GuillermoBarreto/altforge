"""Optional vision-model alt drafts via any OpenAI-compatible chat API.

Keys come from the environment only (ALTFORGE_API_KEY or OPENAI_API_KEY).
Without a key the CLI simply uses the offline suggestions in suggest.py.
"""
from __future__ import annotations

import json
import os
import urllib.request

PROMPT = ("Write concise alt text (one sentence, under 125 characters) for this "
          "image. Describe what matters, do not start with 'image of'.")


class VisionClient:
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1",
                 model: str = "gpt-4o-mini", opener=None):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self._opener = opener or urllib.request.urlopen

    @classmethod
    def from_env(cls) -> "VisionClient | None":
        key = os.environ.get("ALTFORGE_API_KEY") or os.environ.get("OPENAI_API_KEY")
        if not key:
            return None
        return cls(key,
                   base_url=os.environ.get("ALTFORGE_BASE_URL", "https://api.openai.com/v1"),
                   model=os.environ.get("ALTFORGE_MODEL", "gpt-4o-mini"))

    def describe(self, image_url: str, context: str = "") -> str:
        if not image_url.startswith(("http://", "https://")):
            raise ValueError("vision model needs an http(s) image URL")
        prompt = PROMPT + (f" Page section: {context}." if context else "")
        payload = {"model": self.model, "messages": [{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": image_url}}]}]}
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.api_key}"})
        with self._opener(req) as resp:
            data = json.loads(resp.read().decode())
        text = data["choices"][0]["message"]["content"].strip()
        if not text:
            raise RuntimeError("vision model returned empty alt text")
        return text
