import logging
from fastapi import HTTPException
from opentelemetry import trace

from app.llm.client import LLMClient
from app.llm.circuit_breaker import CircuitBreaker


logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

class LLMService:
    def __init__(self, client: LLMClient, circuit_breaker: CircuitBreaker):
        self.client = client
        self.circuit_breaker = circuit_breaker

    def generate(self, prompt: str):
        """
        Genera una respuesta usando el LLM, aplicando protección mediante Circuit Breaker.
        Instrumentado con tracing y logging de dominio.
        """
        
        with tracer.start_as_current_span("llm.generate") as span:
            span.set_attribute("circuit_state", self.circuit_breaker.state.state)

            if not self.circuit_breaker.allow_request():
                logger.warning(
                    "LLM request blocked by circuit breaker",
                    extra={
                        "circuit_state": self.circuit_breaker.state.state,
                        "failure_count": self.circuit_breaker.state.failure_count,
                    },
                )
                span.set_attribute("blocked", True)

                raise HTTPException(
                    status_code=503,
                    detail="Servicio LLM temporalmente no disponible",
                )

            try:
                response = self.client.generate(prompt)

                self.circuit_breaker.record_success()
                
                span.set_attribute("model", response.model)
                span.set_attribute("tokens_used", response.tokens_used)

                logger.info(
                    "LLM generation successful",
                    extra={
                        "model": response.model,
                        "tokens_used": response.tokens_used,
                    },
                )
                
                return response

            except Exception as exc:
                self.circuit_breaker.record_failure()

                span.record_exception(exc)
                span.set_status(trace.Status(trace.StatusCode.ERROR))
                
                logger.error(
                    "LLM generation failed",
                    extra={
                        "model": self.client.model_name,
                        "circuit_state": self.circuit_breaker.state.state,
                    },
                    exc_info=True
                )

                raise HTTPException(
                    status_code=502,
                    detail="Error al comunicarse con el proveedor LLM",
                ) from exc
