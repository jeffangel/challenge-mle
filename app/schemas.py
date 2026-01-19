from pydantic import BaseModel, Field


class InferenceRequest(BaseModel):
    """
    Payload de entrada para inferencia LLM.
    """
    question: str = Field(
        ...,
        description="Pregunta o consulta del usuario",
        min_length=1,
    )
    context: str | None = Field(
        None,
        description="Contexto adicional simulado (documentación interna, etc.)",
    )


class InferenceResponse(BaseModel):
    """
    Respuesta del servicio de inferencia LLM.
    """
    answer: str = Field(
        ...,
        description="Respuesta generada por el modelo LLM",
    )
    model: str = Field(
        ...,
        description="Modelo LLM utilizado para la inferencia",
    )
    latency_ms: float = Field(
        ...,
        description="Latencia total de la inferencia en milisegundos",
        ge=0,
    )
    tokens_used: int = Field(
        ...,
        description="Cantidad de tokens consumidos en la llamada al LLM",
        ge=0,
    )
