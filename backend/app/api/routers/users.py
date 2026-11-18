from fastapi import APIRouter

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def get_users_list():
    return "get1"


@router.get("/me")
def get_user_profile():
    return "get2"


@router.get("/me/friends")
def get_friends():
    return "get3"


@router.post("")
def create_user():
    return "post1"


@router.post("/me/friends")
def add_friend():
    return "post2"


@router.patch("/me")
def update_user_profile():
    return "patch"


@router.delete("/me")
def delete_user():
    return "delete1"


@router.delete("/me/friends")
def delete_friend():
    return "delete2"
