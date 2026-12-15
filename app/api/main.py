from app.api.routers import auth, users
from fastapi import APIRouter

router = APIRouter()
router.include_router(users.router)
router.include_router(auth.router)
