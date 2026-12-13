import hashlib, hmac, os, secrets
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer
from app.models import User

SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
bearer = HTTPBearer()

def hash_password(password: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600_000)
    return f"{salt}${digest.hex()}"

def verify_password(password: str, stored: str) -> bool:
    return hmac.compare_digest(hash_password(password, stored.split("$")[0]), stored)

def create_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(hours=8)
    return jwt.encode({"sub": str(user_id), "exp": expires}, SECRET, algorithm="HS256")

def get_db(request: Request):
    with request.app.state.sessions() as db:
        yield db

def current_user(cred=Depends(bearer), db=Depends(get_db)) -> User:
    try:
        claims = jwt.decode(cred.credentials, SECRET, algorithms=["HS256"])
        user = db.get(User, int(claims["sub"]))
    except jwt.InvalidTokenError:
        user = None
    if not user:
        raise HTTPException(401, "Invalid or expired token")
    return user

def admin_user(user: User = Depends(current_user)) -> User:
    if not user.is_admin:
        raise HTTPException(403, "Admin only")
    return user
