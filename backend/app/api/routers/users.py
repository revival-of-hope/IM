from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def admin_get_users(): ...


@router.get("/me")
def get_user_info(): ...


@router.get("/me/friends")
def get_friends(): ...


@router.post("")
def user_register(): ...


@router.post("/me/friends")
def add_friend(): ...


@router.delete("/me")
def delete_user(): ...


@router.delete("/me/friends")
def delete_friend(): ...
