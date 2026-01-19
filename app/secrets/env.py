import os
from app.secrets.base import SecretProvider


class EnvSecretProvider(SecretProvider):

    def get_secret(self, name: str) -> str:
        value = os.getenv(name)
        if value is None:
            raise RuntimeError(f"Secreto {name} no encontrado en el entorno")
        return value
