"""
CareerOS — Groq LLM Service
Fallback LLM provider using Groq + llama-3.3-70b-versatile
"""
import asyncio
import json
import logging
from typing import Optional
from groq import Groq
from app.config import get_settings

logger = logging.getLogger(__name__)


class GroqService:
    def __init__(self):
        self.settings = get_settings()
        self._client: Optional[Groq] = None
        if self.settings.groq_api_key:
            self._client = Groq(api_key=self.settings.groq_api_key)

    def is_available(self) -> bool:
        return self._client is not None and bool(self.settings.groq_api_key)

    async def generate(self, prompt: str, expect_json: bool = True) -> dict:
        """
        Generate a response from Groq llama-3.3-70b-versatile.
        Returns parsed dict if expect_json=True, else raw text.
        """
        if not self.is_available():
            raise RuntimeError("Groq API key not configured")

        try:
            return await asyncio.to_thread(self._generate_sync, prompt, expect_json)
        except Exception as e:
            logger.error(f"Groq error: {e}")
            raise

    def _generate_sync(self, prompt: str, expect_json: bool) -> dict:
        if expect_json:
            system_prompt = "You are a precise JSON-generating assistant. Always respond with valid JSON only. No markdown, no explanation, no code blocks. Just raw valid JSON."
        else:
            system_prompt = "You are a helpful career guidance AI assistant."

        response = self._client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            temperature=0.7,
            max_tokens=8192,
            response_format={"type": "json_object"} if expect_json else None,
        )

        raw_text = response.choices[0].message.content.strip()

        if expect_json:
            return json.loads(raw_text)
        else:
            return {"text": raw_text}
