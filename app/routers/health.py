import logging
from datetime import datetime

from fastapi import APIRouter, Request
from opentelemetry import metrics, trace


logger = logging.getLogger(__name__)
tracer = trace.get_tracer(__name__)

router = APIRouter(prefix="/health", tags=["Health"])

@router.get("")
def health(request: Request):
    app_state = request.app.state
    
    with tracer.start_as_current_span("health.check") as span:
        uptime = None
        if app_state.started_at:
            uptime = (datetime.utcnow() - app_state.started_at).total_seconds()

        circuit = app_state.llm_circuit_breaker
        llm_state = circuit.state.state

        status = "ok"

        if llm_state in ("open", "half-open"):
            status = "degraded"

        span.set_attribute("status", status)
        span.set_attribute("llm_state", llm_state)

        if status == "degraded":
            logger.warning(
                "Healthcheck degraded",
                extra={
                    "llm_state": llm_state,
                    "uptime_seconds": uptime,
                }
            )

        return {
            "status": status,
            "uptime_seconds": uptime,
            "dependencies": {
                "llm": llm_state
            }
        }
