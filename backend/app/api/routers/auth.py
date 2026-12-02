from fastapi import APIRouter

from app.services.deps import OAuthDep, UserServiceDep
from app.services.schemas import OAuthSchema, TokenSchema


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/access-token")
def sign_token(service: UserServiceDep,form:OAuthDep)->TokenSchema:
    try:
        oauthschema=OAuthSchema(form.username)
        id=service.verify_user(form)