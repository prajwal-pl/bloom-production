from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"


class Bot(Base):
    __tablename__ = "bots"


class Message(Base):
    __tablename__ = "messages"
