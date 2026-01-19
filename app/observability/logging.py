import logging

from app.settings import settings

from opentelemetry.instrumentation.logging import LoggingInstrumentor

def setup_logging() -> None:
    LoggingInstrumentor().instrument(set_logging_format=True)
    level = settings.LOG_LEVEL.upper()
    logging.basicConfig(
        level=level,
        format=(
            "%(asctime)s %(levelname)s "
            "trace_id=%(otelTraceID)s span_id=%(otelSpanID)s "
            "%(name)s - %(message)s"
        ),
    )
