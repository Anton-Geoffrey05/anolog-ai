import logging
import time

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from backend.app.api.incidents import router as incidents_router
from backend.app.core.config import settings
from backend.app.core.logging_config import setup_logging
from backend.app.api.health import router as health_router
from backend.app.schemas.common import APIResponse

# Initialize logging
setup_logging()

logger = logging.getLogger("opsage")


# Create application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "AI-powered IT Incident Detection, "
        "Investigation and Resolution Platform"
    )
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Request monitoring middleware
@app.middleware("http")
async def monitor_requests(request: Request, call_next):

    start_time = time.perf_counter()

    response = await call_next(request)

    duration = round(
        (time.perf_counter() - start_time) * 1000, 2
    )

    logger.info(
        f"{request.method} {request.url.path} "
        f"- Status: {response.status_code} "
        f"- Duration: {duration} ms"
    )

    response.headers["X-Process-Time-Ms"] = str(duration)

    return response


# HTTP exception handler
@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc):

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": str(exc.detail),
            "data": None
        }
    )


# Request validation exception handler
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc):

    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "message": "Request validation failed",
            "data": exc.errors()
        }
    )


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc):

    logger.exception("Unexpected application error")

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "Internal server error",
            "data": None
        }
    )


# Root endpoint
@app.get("/", response_model=APIResponse)
def root():

    return APIResponse(
        success=True,
        message="OpsSage AI backend is running",
        data={
            "application": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "running"
        }
    )


# API versioning
# API versioning
app.include_router(
    health_router,
    prefix="/api/v1",
    tags=["System"]
)

app.include_router(
    incidents_router,
    prefix="/api/v1/incidents",
    tags=["Incidents"]
)


logger.info("OpsSage AI application initialized")