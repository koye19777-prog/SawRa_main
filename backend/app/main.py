
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from .database import (
    Base,
    engine,
    get_db,
    User,
)
from .security import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user,
)
from .vault import save_vault, read_vault

app = FastAPI(
    title="SAWRA All-In-One Vault API",
    version="1.0.0",
)


@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    salt: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class VaultRequest(BaseModel):
    ciphertext_b64: str


@app.get("/")
def home():
    return {"message": "SAWRA Vault API is running"}


@app.post("/auth/register")
def register(
    data: RegisterRequest,
    db: Session = Depends(get_db),
):
    email = data.email.lower()

    if len(data.password) < 12:
        raise HTTPException(
            status_code=400,
            detail="Password must be at least 12 characters",
        )

    existing = db.query(User).filter(
        User.email == email
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    user = User(
        email=email,
        password_hash=hash_password(data.password),
        salt=data.salt,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Account created",
        "salt": user.salt,
    }


@app.post("/auth/login")
def login(
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(
        User.email == data.email.lower()
    ).first()

    if not user or not verify_password(
        data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    token = create_access_token(
        {"sub": str(user.id)}
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "salt": user.salt,
    }


@app.put("/vault")
def upload_vault(
    data: VaultRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    save_vault(
        db,
        user.id,
        data.ciphertext_b64,
    )

    return {"message": "Vault saved"}


@app.get("/vault")
def download_vault(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ciphertext = read_vault(db, user.id)

    return {
        "ciphertext_b64": ciphertext
    }
