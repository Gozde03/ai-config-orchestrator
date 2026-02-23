import uuid
from fastapi import HTTPException, Request, FastAPI
from fastapi.responses import JSONResponse


def hint_for_error(detail: str) -> str:
    d = (detail or "").lower()

    if "ollama" in d and "model" in d:
        return "Ollama model yok. `docker exec -it ollama ollama pull qwen2.5:3b-instruct`"

    if "schema" in d or "values" in d:
        return "Schema/Values servisini kontrol et."

    return "Loglara bak: `docker logs --tail=200 bot-server`."


def raise_user_friendly(status: int, title: str, detail: str, request_id: str):
    raise HTTPException(
        status_code=status,
        detail={
            "request_id": request_id,
            "title": title,
            "detail": detail,
            "hint": hint_for_error(detail),
        },
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def http_handler(request: Request, exc: HTTPException):
        rid = getattr(request.state, "request_id", uuid.uuid4().hex[:10])
        detail = exc.detail if isinstance(exc.detail, dict) else {
            "request_id": rid,
            "title": "Request failed",
            "detail": str(exc.detail),
            "hint": hint_for_error(str(exc.detail)),
        }
        return JSONResponse(status_code=exc.status_code, content={"detail": detail})