from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SERVICE_NAME: str = Field(..., description="Nombre del servicio")
    SERVICE_TITLE: str = Field(..., description="Título del servicio")
    SERVICE_VERSION: str = Field(..., description="Versión del servicio")
    SERVICE_FAILURE_THRESHOLD: int = Field(..., description="Umbral de fallos para el circuito")
    SERVICE_RECOVERY_TIME_SECONDS: float = Field(..., description="Tiempo de recuperación del circuito en segundos")

    LLM_MODEL: str = Field(..., description="Modelo LLM por defecto")
    LLM_TEMPERATURE: float = Field(..., description="Temperatura para generación de texto del LLM")
    ENVIRONMENT: str = Field(..., description="Entorno de ejecución (local, dev, prod)")
    OBSERVABILITY_BACKEND: str = Field(..., description="Backend de observabilidad (stdout, azure)")
    MLFLOW_TRACKING_URI: str = Field(..., description="URI de tracking de MLflow")

    PROMPT_ARTIFACTS_FOLDER: str = Field(..., description="Carpeta de artefactos en MLflow")
    PROMPT_DOMAIN: str = Field(..., description="Dominio del prompt de explicación de conceptos")
    PROMPT_AUDIENCE: str = Field(..., description="Audiencia del prompt de explicación de conceptos")
    PROMPT_EXPLAIN_RUN_ID: str = Field(..., description="Run ID de MLflow para el prompt de explicación de conceptos")
    PROMPT_EXPLAIN_ID: str = Field(..., description="ID del prompt de explicación de conceptos")
    PROMPT_EXPLAIN_VERSION: int = Field(1, description="Versión del prompt de explicación de conceptos")

    RATE_LIMITS: dict[str, dict[str, int]] = Field(..., description="Configuración de rate limits por endpoint")
    LOG_LEVEL: str = Field(..., description="Nivel de log")

    class Config:
        env_file = ".env"
        case_sensitive = False
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()