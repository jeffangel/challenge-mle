import time
from fastapi import HTTPException
from app.settings import settings


_requests: dict[str, list[float]] = {}


def rate_limit(client_id: str, scope: str) -> None:

    if scope not in settings.RATE_LIMITS:
        return
    
    config = settings.RATE_LIMITS[scope]
    REQUESTS = config["requests"]
    WINDOW_SECONDS = config["window_seconds"]

    now = time.perf_counter()
    window_start = now - WINDOW_SECONDS
    
    bucket_key = f"{client_id}:{scope}"

    timestamps = _requests.get(bucket_key, [])
    timestamps = [ts for ts in timestamps if ts > window_start]

    if len(timestamps) >= REQUESTS:
        raise HTTPException(
            status_code=429,
            detail="Límite de solicitudes excedido",
        )

    timestamps.append(now)
    _requests[bucket_key] = timestamps
