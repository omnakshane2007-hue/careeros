"""
CareerOS — LLM Router
Tries Gemini first. Falls back to Groq on retryable failures.
"""
import logging
from app.services.gemini_service import GeminiService
from app.services.groq_service import GroqService
from app.config import get_settings

logger = logging.getLogger(__name__)

_gemini = GeminiService()
_groq = GroqService()


async def llm_generate(prompt: str, expect_json: bool = True) -> tuple[dict, str]:
    """
    Route LLM request. Returns (result_dict, provider_name).
    """
    settings = get_settings()
    primary = settings.llm_provider.lower()

    # Try Gemini
    if primary == "gemini" and _gemini.is_available():
        try:
            result = await _gemini.generate(prompt, expect_json=expect_json)
            return result, "gemini"
        except RuntimeError as e:
            if "GEMINI_RETRYABLE" in str(e) and settings.enable_groq_fallback:
                logger.warning("⚡ Gemini unavailable — switching to Groq fallback")
            else:
                raise
        except Exception as e:
            if settings.enable_groq_fallback:
                logger.warning(f"Gemini failed ({e}) — trying Groq fallback")
            else:
                raise

    # Try Groq (fallback or primary if configured)
    if _groq.is_available():
        try:
            result = await _groq.generate(prompt, expect_json=expect_json)
            return result, "groq"
        except Exception as e:
            logger.error(f"Groq also failed: {e}")
            raise RuntimeError(f"All LLM providers failed. Last error: {e}")

    raise RuntimeError(
        "No LLM providers configured. Please set GEMINI_API_KEY or GROQ_API_KEY in your .env file."
    )
