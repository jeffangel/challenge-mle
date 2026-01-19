import logging
from app.prompts.loader import load_prompt_from_mlflow

logger = logging.getLogger(__name__)


def get_prompt(app, prompt_id: str, run_id: str, version: int, prompts_folder: str) :
    """
    Obtiene un prompt desde el registry.
    Si no existe, lo carga desde MLflow (lazy loading).
    """
    registry = app.state.prompt_registry

    if registry.has(prompt_id):
        return registry.get(prompt_id)

    logger.info(
        "Prompt %s no encontrado en cache. Cargando desde MLflow (run_id=%s, version=%s)",
        prompt_id,
        run_id,
        version,
    )

    prompt = load_prompt_from_mlflow(
        run_id=run_id,
        prompt_id=prompt_id,
        version=version,
        prompts_folder=prompts_folder,
    )

    registry.register(prompt)
    return prompt
