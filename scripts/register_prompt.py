import os
import argparse
from pathlib import Path

import mlflow
import yaml


REQUIRED_FIELDS = ["id", "version", "use_case", "prompt"]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Registrar prompt LLM en MLflow"
    )

    parser.add_argument(
        "--mlflow-tracking-uri",
        default=os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"),
        help="URI de tracking de MLflow",
    )

    parser.add_argument(
        "--mlflow-experiment-name",
        default=os.getenv("MLFLOW_EXPERIMENT_NAME", "prompt-registry"),
        help="Nombre del experimento de MLflow",
    )

    parser.add_argument(
        "--prompt-path",
        type=Path,
        required=True,
        help="Ruta al archivo YAML del prompt",
    )

    return parser.parse_args()


def register_prompt(tracking_uri: str, experiment_name: str, prompt_path: Path) -> None:
    if not prompt_path.exists():
        raise FileNotFoundError(f"Archivo de prompt no encontrado: {prompt_path}")

    mlflow.set_tracking_uri(tracking_uri)
    mlflow.set_experiment(experiment_name)

    prompt_data = yaml.safe_load(prompt_path.read_text())

    missing = [f for f in REQUIRED_FIELDS if f not in prompt_data]
    if missing:
        raise ValueError(f"Prompt inválido. Faltan campos: {missing}")

    prompt_id = prompt_data["id"]
    version = prompt_data["version"]

    expected_filename = f"{prompt_id}_v{version}.yaml"
    if prompt_path.name != expected_filename:
        raise ValueError(
            "Contrato violado.\n"
            f"Archivo esperado: {expected_filename}\n"
            f"Archivo actual: {prompt_path.name}"
        )

    run_name = f"prompt::{prompt_id}::v{version}"

    with mlflow.start_run(run_name=run_name):
        mlflow.set_tag("asset_type", "prompt")
        mlflow.set_tag("prompt_id", prompt_id)
        mlflow.set_tag("prompt_version", version)
        mlflow.set_tag("use_case", prompt_data["use_case"])
        mlflow.set_tag("stage", prompt_data.get("stage", "dev"))
        mlflow.set_tag("llm_family", prompt_data.get("llm_family", "gpt"))

        mlflow.log_param("prompt_length", len(prompt_data["prompt"]))

        mlflow.log_artifact(
            str(prompt_path),
            artifact_path="prompts",
        )

    print(f"Prompt registrado: {run_name}")


def main() -> None:
    args = parse_args()

    register_prompt(
        tracking_uri=args.mlflow_tracking_uri,
        experiment_name=args.mlflow_experiment_name,
        prompt_path=args.prompt_path,
    )


if __name__ == "__main__":
    main()
