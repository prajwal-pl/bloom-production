import jwt
import os
from datetime import timedelta, datetime, timezone
from typing import Annotated
from db.db import get_db_session, AsyncSession
from db.models import User
from sqlalchemy import select
from dotenv import load_dotenv

from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer

load_dotenv()

SECRET_KEY = os.environ.get("SECRET_KEY")
ALGORITHM = "HS256"
TOKEN_TTL = timedelta(days=1)

oauth2_scheme = OAuth2PasswordBearer("/auth/token")


def create_access_token(user_id):
    payload = {
        "sub": user_id,
        "exp": datetime.now(timezone.utc) + TOKEN_TTL,
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
    except jwt.InvalidTokenError:
        raise credentials_exception

    user = await session.scalar(select(User).where(User.id == user_id))
    if user is None:
        raise credentials_exception
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
