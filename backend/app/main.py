
import app.models  # noqa: F401

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1.router import api_router
from app.core.config import settings


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="API de gestao da AJR Refrigeracao.",
)


@app.middleware("http")
async def validate_request_origin(
    request: Request,
    call_next,
):
    methods_requiring_origin_validation = {
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    }

    origin = request.headers.get("origin")

    if (
        request.method in methods_requiring_origin_validation
        and origin is not None
        and origin.rstrip("/") not in settings.allowed_origins
    ):
        return JSONResponse(
            status_code=403,
            content={
                "detail": "Origem da requisição não autorizada.",
            },
        )

    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Accept"],
)


app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)


@app.get("/", tags=["Root"])
def root():
    return {
        "message": "AJR Refrigeracao API",
        "docs": "/docs",
    }
