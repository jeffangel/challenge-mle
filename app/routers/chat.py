from fastapi import APIRouter, Depends
from app.security.dependencies import rate_limit_chat

router = APIRouter(prefix="/chat", tags=["Chat"])

@router.post("")
def chat(auth: None = Depends(rate_limit_chat)):
    return {"mock": "mock"}
