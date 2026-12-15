from fastapi import FastAPI
from app.api.exception_handler import register_exception_handlers
from app.api.main import router

app = FastAPI(
    title="demo",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.include_router(router, prefix="/api")
register_exception_handlers(app)
