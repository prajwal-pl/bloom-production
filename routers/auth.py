from fastapi import APIRouter, Depends, HTTPException
from db.schema import RegisterUserInput, LoginUserInput
from db.models import User
from auth import create_access_token
from sqlalchemy import select
from typing import Annotated
from db.db import get_db_session, AsyncSession
from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    responses={404: {"description": "Not found"}},
)


@router.post("/register", status_code=201)
async def register_user(
    input: RegisterUserInput, session: Annotated[AsyncSession, Depends(get_db_session)]
):
    existing = await session.execute(select(User).where(User.email == input.email))
    if existing.scalars().first() is not None:
        return {"error": "User already exists"}

    hashed_password = password_hasher.hash(input.password)

    new_user = User(**input.model_dump(exclude={"password"}), password=hashed_password)
    session.add(new_user)
    await session.commit()

    token = create_access_token(new_user.id)

    return {
        "message": "User registered",
        "token": token,
    }


@router.post("/login", status_code=200)
async def login_user(
    input: LoginUserInput, session: Annotated[AsyncSession, Depends(get_db_session)]
):

    existing = await session.execute(select(User).where(User.email == input.email))

    if not existing.scalars().first():
        raise HTTPException(status_code=404, detail="User not found")

    verify_password = password_hasher.verify(
        input.password, existing.scalars().first().password
    )

    if not verify_password:
        raise HTTPException(status_code=400, detail="Invalid password")

    token = create_access_token(existing.scalars().first().id)

    return {"message": "User logged in", "token": token}
