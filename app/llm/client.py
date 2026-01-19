import logging
import time
from dataclasses import dataclass

from google import genai
from google.genai import types
from opentelemetry import trace

from app.llm.exceptions import LLMProviderError

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

@dataclass
class LLMResponse:
    answer: str
    model: str
    tokens_used: int
    latency_ms: float


class LLMClient:
    """
    Cliente simple para realizar inferencia con Gemini usando el SDK oficial
    google-genai (GA).
    """

    def __init__(self, api_key: str, model: str, temperature: float):
        self.model_name = model
        self.client = genai.Client(api_key=api_key)

        self.generation_config = types.GenerateContentConfig(
            temperature=temperature,
        )
        

    def generate(self, prompt: str) -> LLMResponse:

        with tracer.start_as_current_span("llm.provider.call") as span:
            span.set_attribute("model", self.model_name)

            logger.debug(
                "Calling LLM provider",
                extra={
                    "model": self.model_name,
                }
            )

            start_time = time.perf_counter()

            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=self.generation_config
                )

            except Exception as exc:
                
                span.record_exception(exc)
                span.set_status(trace.Status(trace.StatusCode.ERROR))
                logger.error(
                    "LLM provider call failed",
                    extra={
                        "model": self.model_name,
                    },
                    exc_info=True
                )

                raise LLMProviderError(f"Gemini provider error: {exc}") from exc

            latency_ms = (time.perf_counter() - start_time) * 1000

            answer = response.text or ""

            tokens_used = (response.usage_metadata.total_token_count if response.usage_metadata else 0)

            
            span.set_attribute("latency_ms", round(latency_ms, 2))
            span.set_attribute("tokens_used", tokens_used)
            logger.info(
                "LLM provider call succeeded",
                extra={
                    "provider": "google-gemini",
                    "model": self.model_name,
                    "latency_ms": round(latency_ms, 2),
                    "tokens_used": tokens_used,
                }
            )

            return LLMResponse(
                answer=answer,
                model=self.model_name,
                tokens_used=tokens_used,
                latency_ms=round(latency_ms, 2),
            )
