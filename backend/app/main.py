"""FastAPI Modular Monolith Entry Point, Middleware, Error Envelope နှင့် Router Mounting။"""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.config.database import SessionLocal, engine, ensure_postgres_extensions
from app.config.security import AppError, SensitiveDataLoggingFilter
from app.config.settings import settings
from app.controllers.admin_controller import ensure_roles_seeded
from app.controllers.knowledge_controller import (
    ensure_categories_seeded,
    expire_overdue_articles,
)
from app.routes import (
    admin_routes,
    ai_routes,
    appointment_routes,
    auth_routes,
    encounter_routes,
    face_routes,
    inventory_routes,
    knowledge_routes,
    patient_routes,
    pharmacy_routes,
    sync_routes,
    telehealth_routes,
)


def _configure_safe_logging() -> None:
    """PHI နှင့် Credentials မပေါက်ကြားစေရန် Logging Filter တပ်ဆင်ခြင်း (NFR-SEC-008)။"""
    root_logger = logging.getLogger()
    safe_filter = SensitiveDataLoggingFilter()
    for handler in root_logger.handlers:
        handler.addFilter(safe_filter)
    root_logger.addFilter(safe_filter)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Startup တွင် Database extensions, Seed data နှင့် Overdue review expiry check လုပ်ဆောင်ခြင်း။"""
    _configure_safe_logging()
    try:
        ensure_postgres_extensions(engine)
        with SessionLocal() as db:
            ensure_roles_seeded(db)
            ensure_categories_seeded(db)
            expire_overdue_articles(db)
    except SQLAlchemyError:
        # DB မစတင်ရသေးသော CI/Unit-test ပတ်ဝန်းကျင်များတွင် Startup crash မဖြစ်စေရန်
        logging.getLogger(__name__).warning("Database startup seed skipped (DB unreachable).")
    yield


app = FastAPI(
    title=settings.app_name,
    version="3.0.0",
    description=(
        "Smart Clinic EMR, Tele-Health & Bilingual Medical Knowledge Hub API "
        "(SRS SC-EMR-SRS-003-MY)"
    ),
    lifespan=lifespan,
)

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_id_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Request တစ်ခုချင်းစီအတွက် Request-ID သတ်မှတ်ခြင်း (Error Envelope traceability)။"""
    req_id = request.headers.get("X-Request-ID") or str(uuid4())
    request.state.request_id = req_id
    response = await call_next(request)
    response.headers["X-Request-ID"] = req_id
    return response


def _error_envelope(
    status_code: int,
    code: str,
    message: str,
    request: Request,
    details: object = None,
) -> JSONResponse:
    req_id = getattr(request.state, "request_id", str(uuid4()))
    return JSONResponse(
        status_code=status_code,
        content={
            "error": {
                "code": code,
                "message": message,
                "details": jsonable_encoder(details),
                "request_id": req_id,
            }
        },
    )


@app.exception_handler(AppError)
async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
    return _error_envelope(
        status_code=exc.status_code,
        code=exc.code,
        message=exc.message,
        request=request,
        details=exc.details,
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    return _error_envelope(
        status_code=422,
        code="VALIDATION_ERROR",
        message="ထည့်သွင်းထားသော အချက်အလက်များ မှန်ကန်မှုမရှိပါ (422 Unprocessable Content)။",
        request=request,
        details=exc.errors(),
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    return _error_envelope(
        status_code=exc.status_code,
        code=f"HTTP_{exc.status_code}",
        message=str(exc.detail),
        request=request,
    )


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """စနစ် ကျန်းမာရေးစစ်ဆေးမှု Endpoint။"""
    return {"status": "ok", "service": settings.app_name}


app.include_router(auth_routes.router)
app.include_router(face_routes.router)
app.include_router(patient_routes.router)
app.include_router(appointment_routes.router)
app.include_router(encounter_routes.router)
app.include_router(pharmacy_routes.router)
app.include_router(inventory_routes.router)
app.include_router(telehealth_routes.router)
app.include_router(knowledge_routes.router)
app.include_router(ai_routes.router)
app.include_router(sync_routes.router)
app.include_router(admin_routes.router)
