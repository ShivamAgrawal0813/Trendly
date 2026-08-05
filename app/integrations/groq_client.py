"""
Resilient Groq LLM Client Integration.

Supports primary and fallback API key failover, exponential backoff retry loops,
json_mode formatting, and zero API key leakage in logs.
"""

import json
import time
from typing import Any, Dict, List, Optional
from groq import Groq, APIConnectionError, APIStatusError, RateLimitError

from app.core.config import settings
from app.core.exceptions import ExternalServiceException
from app.core.logging import logger


class GroqClientService:
    """Resilient client wrapper for Groq LLM API with key failover."""

    def __init__(
        self,
        primary_key: Optional[str] = None,
        fallback_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        raw_primary = primary_key if primary_key is not None else settings.GROQ_PRIMARY_API_KEY
        raw_fallback = fallback_key if fallback_key is not None else settings.GROQ_FALLBACK_API_KEY

        self.primary_key = raw_primary.strip().strip('"').strip("'")
        self.fallback_key = raw_fallback.strip().strip('"').strip("'")
        self.model = model or settings.GROQ_MODEL or "llama-3.3-70b-versatile"
        self.max_retries = settings.GROQ_MAX_RETRIES or 3
        self.retry_delay = settings.GROQ_RETRY_DELAY or 1.0

        self._active_key = self.primary_key
        self._active_client: Optional[Groq] = None

    def _get_client_for_key(self, api_key: str) -> Groq:
        """Instantiate Groq client for a given API key."""
        if not api_key:
            raise ExternalServiceException("Groq API key is empty or unconfigured", service_name="groq")
        return Groq(api_key=api_key)

    def _mask_key(self, api_key: str) -> str:
        """Return masked key for safe logging."""
        if not api_key or len(api_key) < 8:
            return "***"
        return f"{api_key[:4]}...{api_key[-4:]}"

    def generate_completion(
        self,
        messages: List[Dict[str, str]],
        json_mode: bool = False,
        temperature: float = 0.0,
        max_tokens: int = 1024,
    ) -> str:
        """
        Generate LLM completion with exponential retry and key failover.
        """
        if not messages:
            raise ValueError("Messages list cannot be empty")

        response_format = {"type": "json_object"} if json_mode else None

        # Attempt execution using primary key first, then fallback key if primary fails
        keys_to_try = [self.primary_key]
        if self.fallback_key and self.fallback_key != self.primary_key:
            keys_to_try.append(self.fallback_key)

        last_exception: Optional[Exception] = None

        for key_idx, current_key in enumerate(keys_to_try):
            key_label = "primary" if key_idx == 0 else "fallback"
            masked_key = self._mask_key(current_key)

            if not current_key:
                logger.warning(f"Groq {key_label} API key is missing. Skipping.")
                continue

            client = self._get_client_for_key(current_key)

            for attempt in range(1, self.max_retries + 1):
                try:
                    logger.info(
                        f"Executing Groq LLM completion (model='{self.model}', key='{key_label}:{masked_key}', "
                        f"attempt={attempt}/{self.max_retries}, json_mode={json_mode})"
                    )

                    kwargs: Dict[str, Any] = {
                        "model": self.model,
                        "messages": messages,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                    }
                    if response_format:
                        kwargs["response_format"] = response_format

                    completion = client.chat.completions.create(**kwargs)

                    content = completion.choices[0].message.content or ""
                    logger.info(f"Groq LLM call succeeded using {key_label} key (response length={len(content)} chars)")
                    return content.strip()

                except RateLimitError as rle:
                    last_exception = rle
                    wait_time = self.retry_delay * (2 ** (attempt - 1))
                    logger.warning(
                        f"Groq RateLimitError on attempt {attempt}/{self.max_retries} ({key_label} key). "
                        f"Retrying in {wait_time}s... Error: {str(rle)}"
                    )
                    time.sleep(wait_time)

                except (APIConnectionError, APIStatusError) as status_err:
                    last_exception = status_err
                    wait_time = self.retry_delay * (2 ** (attempt - 1))
                    logger.warning(
                        f"Groq API Error status on attempt {attempt}/{self.max_retries} ({key_label} key). "
                        f"Retrying in {wait_time}s... Error: {str(status_err)}"
                    )
                    time.sleep(wait_time)

                except Exception as exc:
                    last_exception = exc
                    logger.error(f"Unexpected error calling Groq LLM ({key_label} key): {str(exc)}")
                    break  # Non-retryable error, try next key

            logger.warning(f"Groq {key_label} API key exhausted retries without success.")

        # If all keys and retries fail, raise domain exception
        err_msg = f"All Groq API key attempts failed: {str(last_exception)}" if last_exception else "Groq API unavailable"
        logger.error(err_msg)
        raise ExternalServiceException(message=err_msg, service_name="groq")


# Module Singleton Instance
groq_client = GroqClientService()
