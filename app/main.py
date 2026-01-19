import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from app.routers import health, infer, chat
from app.errors import validation_exception_handler
from app.startup import init_app, init_prompts
from app.observability.otel_factory import configure_otel
from app.observability.logging import setup_logging
from app.settings import settings
from app.observability.middleware import setup_observability_middleware

setup_logging()
logger = logging.getLogger(__name__)
configure_otel(service_name=settings.SERVICE_NAME)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Inicializa dependencias una sola vez al arrancar el contenedor.
    """
    init_app(app)
    init_prompts(app)

    yield

    logger.info("Aplicación apagándose correctamente")


app = FastAPI(title=settings.SERVICE_TITLE, version=settings.SERVICE_VERSION, lifespan=lifespan)

setup_observability_middleware(app)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(health.router)
app.include_router(infer.router)
app.include_router(chat.router)