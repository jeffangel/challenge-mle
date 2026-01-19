from fastapi import Depends
from app.security.api_key import verify_api_key
from app.security.rate_limit import rate_limit


def rate_limit_infer(client_id: str = Depends(verify_api_key)) -> None:
    rate_limit(client_id, scope="infer")

def rate_limit_chat(client_id: str = Depends(verify_api_key)) -> None:
    rate_limit(client_id, scope="chat")