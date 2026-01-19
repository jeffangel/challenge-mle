from fastapi import FastAPI
from opentelemetry.instrumentation.asgi import OpenTelemetryMiddleware
from opentelemetry.instrumentation.requests import RequestsInstrumentor


def setup_observability_middleware(app: FastAPI) -> None:
    """
    Configura la observabilidad de la aplicación de forma segura:
    - Instrumenta FastAPI vía middleware ASGI (NO lifespan)
    - Instrumenta requests salientes
    """

    app.add_middleware(OpenTelemetryMiddleware)
    RequestsInstrumentor().instrument()
