"""Authentication service using Supabase Auth + JWT."""
import os
from datetime import datetime, timedelta
from typing import Optional
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from database.connection import get_supabase, get_supabase_anon

load_dotenv()

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRE_MINUTES", "1440"))

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer()


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: dict) -> str:
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=EXPIRE_MINUTES)
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")


async def register_user(email: str, password: str, full_name: str, role: str = "recruiter") -> dict:
    """Register a new user via Supabase Auth."""
    client = get_supabase_anon()
    try:
        res = client.auth.sign_up({
            "email": email,
            "password": password,
            "options": {"data": {"full_name": full_name, "role": role}}
        })
        if res.user is None:
            raise HTTPException(status_code=400, detail="Registration failed")
        return {"user_id": res.user.id, "email": email, "role": role, "full_name": full_name}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


async def login_user(email: str, password: str) -> dict:
    """Authenticate user and return JWT token."""
    client = get_supabase_anon()
    try:
        res = client.auth.sign_in_with_password({"email": email, "password": password})
        if res.user is None:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        # Fetch profile for role
        db = get_supabase()
        profile = db.table("profiles").select("*").eq("id", res.user.id).single().execute()
        role = profile.data.get("role", "recruiter") if profile.data else "recruiter"
        full_name = profile.data.get("full_name", "") if profile.data else ""

        token = create_access_token({
            "sub": res.user.id,
            "email": email,
            "role": role,
            "full_name": full_name,
        })
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": res.user.id,
            "email": email,
            "role": role,
            "full_name": full_name,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid credentials")


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)) -> dict:
    """Dependency: decode JWT and return current user payload."""
    return decode_token(credentials.credentials)


def require_role(*roles: str):
    """Dependency factory: require one of the specified roles."""
    def checker(user: dict = Depends(get_current_user)):
        if user.get("role") not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user
    return checker
