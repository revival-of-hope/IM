from datetime import timedelta

from fastapi import APIRouter, HTTPException
from app.core.config import settings
from app.core.security import create_token
from app.models.exceptions import InvalidCredentials
from app.services.deps import OAuthDep, UserServiceDep
from app.services.schemas import OAuthSchema, TokenSchema

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/access-token")
def sign_token(service: UserServiceDep, form: OAuthDep) -> TokenSchema:
    try:
        oauthschema = OAuthSchema(
            email=form.username,
            password=form.password,
        )
        id = service.verify_user(oauthschema)
    except InvalidCredentials as e:
        raise HTTPException(
            status_code=401,
            detail="Incorrect name or password",
        ) from e
    token = TokenSchema(
        access_token=create_token(
            id,
            expires_delta=timedelta(
                minutes=settings.TOKEN_EXPIRE_MINUTES,
            ),
        )
    )
    return token
