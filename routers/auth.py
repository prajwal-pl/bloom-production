from fastapi import APIRouter

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    responses={404: {"description": "Not found"}},
)


@router.post("/register", status_code=201)
def register_user():
    return {"message": "User registered"}


@router.post("/login", status_code=200)
def login_user():
    return {"message": "User logged in"}
