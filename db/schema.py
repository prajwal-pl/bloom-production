from pydantic import BaseModel


class RegisterUserInput(BaseModel):
    name: str
    email: str
    password: str


class LoginUserInput(BaseModel):
    email: str
    password: str
