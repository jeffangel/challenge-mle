from app.secrets.env import EnvSecretProvider

def get_secret_provider():

    return EnvSecretProvider()
