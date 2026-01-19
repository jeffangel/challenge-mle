from fastapi import FastAPI
from datetime import datetime

import mlflow

from app.settings import settings
from app.llm.client import LLMClient
from app.llm.circuit_breaker import CircuitBreaker
from app.secrets.factory import get_secret_provider


def init_app(app: FastAPI) -> None:
    """
    Inicializa dependencias globales de la aplicación.
    """
    secrets = get_secret_provider()

    app.state.llm_client = LLMClient(
        api_key=secrets.get_secret("GOOGLE_API_KEY"),
        model=settings.LLM_MODEL,
        temperature=settings.LLM_TEMPERATURE,
    )

    app.state.service_api_key = secrets.get_secret("SERVICE_API_KEY")
    app.state.started_at = datetime.utcnow()
    app.state.llm_circuit_breaker = CircuitBreaker(
        failure_threshold=settings.SERVICE_FAILURE_THRESHOLD,
        recovery_timeout=settings.SERVICE_RECOVERY_TIME_SECONDS,
    )

    mlflow.set_tracking_uri(settings.MLFLOW_TRACKING_URI)