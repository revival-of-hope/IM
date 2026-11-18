from fastapi import FastAPI
from app.api.main import router
from app.core.db import init_db

app = FastAPI()
app.include_router(router)


@app.get("/health")
def health_check() -> str:
    return "ok"
