DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be set")


import os

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
)
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    relationship,
)

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./vault.db",
)

connect_args = {}

if DATABASE_URL.startswith("sqlite"):
    connect_args = {
        "check_same_thread": False
    }

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False,
    )

    password_hash = Column(
        String(255),
        nullable=False,
    )

    salt = Column(
        String(255),
        nullable=False,
    )

    vault = relationship(
        "VaultData",
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )


class VaultData(Base):
    __tablename__ = "vault_data"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False,
    )

    ciphertext_b64 = Column(
        Text,
        nullable=False,
    )

    user = relationship(
        "User",
        back_populates="vault",
    )


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
