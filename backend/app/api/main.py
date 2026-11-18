from app.api.routers import users
from fastapi import APIRouter

router = APIRouter()
router.include_router(users.router)
