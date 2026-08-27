"""
CareerOS — Gemini LLM Service
Primary conversational intelligence using Google Gemini API via google-genai SDK
"""
import asyncio
import json
import logging
from app.config import get_settings

logger = logging.getLogger(__name__)


class GeminiService:
    def __init__(self):
        self.settings = get_settings()
        self._client = None
        self._configured = False
        if self.settings.gemini_api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.settings.gemini_api_key)
                self._configured = True
                self._sdk = "new"
            except ImportError:
                try:
                    import google.generativeai as genai_legacy
                    genai_legacy.configure(api_key=self.settings.gemini_api_key)
                    self._legacy = genai_legacy
                    self._configured = True
                    self._sdk = "legacy"
                except ImportError:
                    logger.error("No Gemini SDK available. Install google-genai or google-generativeai")

    def is_available(self) -> bool:
        return self._configured and bool(self.settings.gemini_api_key)

    async def generate(self, prompt: str, expect_json: bool = True) -> dict:
        """
        Generate a response from Gemini.
        Returns parsed dict if expect_json=True, else raw text dict.
        """
        if not self.is_available():
            raise RuntimeError("Gemini API key not configured")

        try:
            if expect_json:
                full_prompt = (
                    f"{prompt}\n\n"
                    "IMPORTANT: Respond with ONLY valid JSON. "
                    "No markdown code blocks, no explanatory text. Just raw JSON."
                )
            else:
                full_prompt = prompt

            if getattr(self, "_sdk", None) == "new":
                raw_text = await asyncio.to_thread(self._generate_new_sdk_sync, full_prompt)
            else:
                raw_text = await asyncio.to_thread(self._generate_legacy_sdk_sync, full_prompt)

            raw_text = raw_text.strip()

            if expect_json:
                # Strip markdown code fences if LLM wrapped in ```json ... ```
                if raw_text.startswith("```"):
                    lines = raw_text.split("\n")
                    if lines[0].startswith("```"):
                        lines = lines[1:]
                    if lines and lines[-1].strip() == "```":
                        lines = lines[:-1]
                    raw_text = "\n".join(lines).strip()
                return json.loads(raw_text)
            else:
                return {"text": raw_text}

        except json.JSONDecodeError as e:
            logger.error(f"Gemini JSON parse error: {e}. Raw text was:\n{raw_text[:200] if 'raw_text' in locals() else 'None'}")
            raise ValueError(f"Gemini returned invalid JSON: {e}")
        except Exception as e:
            error_msg = str(e).lower()
            if any(kw in error_msg for kw in [
                "quota", "rate", "resource_exhausted", "429", "503",
                "unavailable", "overloaded", "deadline_exceeded"
            ]):
                logger.warning(f"Gemini retryable error — triggering fallback: {e}")
                raise RuntimeError(f"GEMINI_RETRYABLE: {e}")
            logger.error(f"Gemini error: {e}")
            raise

    def _generate_new_sdk_sync(self, prompt: str) -> str:
        """Use new google-genai SDK with prioritized fast, high-quota models."""
        candidate_models = [
            "gemini-flash-lite-latest",
            "gemini-2.5-flash-lite",
            "gemini-3.6-flash",
            "gemini-3.5-flash",
            "gemini-flash-latest"
        ]
        last_err = None
        for model_name in candidate_models:
            try:
                response = self._client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                if response.text:
                    return response.text
            except Exception as e:
                last_err = e
                err_str = str(e).lower()
                # If model not available or 404, try next candidate
                if "not found" in err_str or "no longer available" in err_str or "503" in err_str:
                    continue
                raise e
        raise last_err

    def _generate_legacy_sdk_sync(self, prompt: str) -> str:
        """Use legacy google-generativeai SDK synchronously inside thread."""
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = self._legacy.GenerativeModel(
                model_name="gemini-1.5-flash",
                generation_config=self._legacy.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=8192,
                ),
            )
            response = model.generate_content(prompt)
            return response.text
