import yaml
import mlflow
import tempfile
from pathlib import Path


def load_prompt_from_mlflow(run_id: str, prompt_id: str, version: int, prompts_folder: str) -> dict:
    tmp_dir = Path(tempfile.mkdtemp(prefix="mlflow_prompt_"))
    filename = f"{prompt_id}_v{version}.yaml"

    mlflow.artifacts.download_artifacts(
        run_id=run_id,
        artifact_path=f"{prompts_folder}/{filename}",
        dst_path=str(tmp_dir),
    )

    local_path = tmp_dir / filename

    if not local_path.exists():
        raise FileNotFoundError(f"Prompt no encontrado: {filename}")

    return yaml.safe_load(local_path.read_text())