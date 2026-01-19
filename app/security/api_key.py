from fastapi import Header, HTTPException, Request


def verify_api_key(request: Request, x_api_key: str = Header(..., alias="X-API-Key")) -> str:

    service_api_key = request.app.state.service_api_key

    if x_api_key != service_api_key:
        raise HTTPException(status_code=401, detail="No autorizado")

    return "default-client"
