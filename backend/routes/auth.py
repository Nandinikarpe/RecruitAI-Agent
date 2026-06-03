"""Authentication routes."""
from fastapi import APIRouter
from schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from services.auth_service import register_user, login_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", summary="Register a new user")
async def register(body: RegisterRequest):
    result = await register_user(body.email, body.password, body.full_name, body.role)
    return {"message": "Registration successful. Please verify your email.", "data": result}


@router.post("/login", response_model=TokenResponse, summary="Login and get JWT token")
async def login(body: LoginRequest):
    return await login_user(body.email, body.password)
