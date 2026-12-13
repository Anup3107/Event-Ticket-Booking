from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.models import User
from app.security import create_token, get_db, hash_password, verify_password

router = APIRouter(prefix="/api/auth")

class Credentials(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

@router.post("/register", status_code=201)
def register(body: Credentials, db=Depends(get_db)):
    db.add(User(email=body.email.lower(), password_hash=hash_password(body.password)))
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    return {"message": "Registered"}

@router.post("/login")
def login(body: Credentials, db=Depends(get_db)):
    user = db.scalar(select(User).where(User.email == body.email.lower()))
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return {"access_token": create_token(user.id), "is_admin": user.is_admin}
