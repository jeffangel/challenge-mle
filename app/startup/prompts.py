import logging

from fastapi import FastAPI

from app.prompts.registry import PromptRegistry
from app.settings import settings

logger = logging.getLogger(__name__)

REQUIRED_PROMPT_FIELDS = {"id", "version", "prompt"}


def init_prompts(app: FastAPI):
    app.state.prompt_registry = PromptRegistry()