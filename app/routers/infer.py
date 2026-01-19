import time
import logging
from fastapi import APIRouter, Depends, Request
from opentelemetry import trace, metrics

from app.schemas import InferenceRequest, InferenceResponse
from app.security.dependencies import rate_limit_infer
from app.prompts.render import render_prompt
from app.settings import settings
from app.llm.llm_service import LLMService
from app.prompts.service import get_prompt

logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)
meter = metrics.get_meter(__name__)

infer_requests = meter.create_counter(
    "infer_requests_total",
    description="Total de solicitudes de inferencia",
)

infer_errors = meter.create_counter(
    "infer_errors_total",
    description="Errores de inferencia",
)


infer_latency = meter.create_histogram(
    "infer_latency_ms",
    description="Latencia de inferencia (ms)",
)

router = APIRouter(prefix="/infer", tags=["inference"])


@router.post("", response_model=InferenceResponse)
async def infer(payload: InferenceRequest, request: Request, auth: None = Depends(rate_limit_infer)) -> InferenceResponse:
    logger.info(
        "Inference request received",
        extra={
            "endpoint": "/infer",
            "question_length": len(payload.question),
        },
    )

    with tracer.start_as_current_span("infer.request") as span:
        span.set_attribute("endpoint", "/infer")
        span.set_attribute("question_length", len(payload.question))

        start_time = time.perf_counter()

        if not payload.question.strip():
            return InferenceResponse(
                answer="", model=settings.LLM_MODEL, latency_ms=0, tokens_used=0
            )

        llm_service = LLMService(
            client=request.app.state.llm_client,
            circuit_breaker=request.app.state.llm_circuit_breaker,
        )

        prompt_data = get_prompt(
            app=request.app,
            run_id=settings.PROMPT_EXPLAIN_RUN_ID,
            prompt_id=settings.PROMPT_EXPLAIN_ID,
            version=settings.PROMPT_EXPLAIN_VERSION,
            prompts_folder=settings.PROMPT_ARTIFACTS_FOLDER
        )

        rendered_prompt = render_prompt(
            template=prompt_data["prompt"],
            variables={
                "domain": settings.PROMPT_DOMAIN,
                "question": payload.question,
                "audience": settings.PROMPT_AUDIENCE,
            },
        )

        try:
            response = llm_service.generate(rendered_prompt)
            latency_ms = (time.perf_counter() - start_time) * 1000
        except Exception as exc:
            infer_errors.add(1, {"model": settings.LLM_MODEL})
            logger.error("LLM inference error: %s", exc)
            raise

        infer_requests.add(1, {"model": response.model})
        infer_latency.record(
            latency_ms, attributes={"model": response.model, "endpoint": "/infer"}
        )

        logger.info(
            "LLM inference completed",
            extra={
                "latency_ms": round(latency_ms, 2),
                "prompt_id": prompt_data["id"],
                "prompt_version": prompt_data["version"],
                "model": response.model,
                "tokens_used": response.tokens_used
            },
        )

        return InferenceResponse(
            answer=response.answer,
            model=response.model,
            latency_ms=round(latency_ms, 2),
            tokens_used=response.tokens_used,
        )
