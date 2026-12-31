import os
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
    VerifyMismatchError,
)
from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr

from database import get_connection

load_dotenv()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "60")
)

if not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is not configured.")

password_hasher = PasswordHasher()
router = APIRouter(prefix="/auth", tags=["Authentication"])

ALLOWED_FRONTEND_ORIGINS = {
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    if origin.strip()
}


def validate_request_origin(request: Request) -> None:
    if request.method in {"POST", "PUT", "PATCH", "DELETE"}:
        origin = request.headers.get("origin")

        if not origin or origin.rstrip("/") not in ALLOWED_FRONTEND_ORIGINS:
            raise HTTPException(
                status_code=403,
                detail="Request origin not allowed.",
            )

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def create_access_token(staff_user_id: int) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(staff_user_id),
        "exp": expires_at,
    }

    return jwt.encode(payload, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def get_current_staff(request: Request) -> dict:
    validate_request_origin(request)
    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=401,
            detail="Authentication required.",
        )

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM],
        )
        staff_user_id = int(payload["sub"])
    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired session.",
        )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT staff_user_id, full_name, email, role, is_active
                FROM staff_users
                WHERE staff_user_id = %s
                """,
                (staff_user_id,),
            )
            staff = cur.fetchone()

    if not staff or not staff[4]:
        raise HTTPException(
            status_code=401,
            detail="Staff account is unavailable.",
        )

    return {
        "staff_user_id": staff[0],
        "full_name": staff[1],
        "email": staff[2],
        "role": staff[3],
    }

@router.post("/login")
def login(
    credentials: LoginRequest,
    response: Response,
    request: Request,
):
    validate_request_origin(request)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT staff_user_id, full_name, email,
                       password_hash, role, is_active
                FROM staff_users
                WHERE LOWER(email) = LOWER(%s)
                """,
                (str(credentials.email),),
            )
            staff = cur.fetchone()

    if (
        not staff
        or not staff[5]
        or not verify_password(credentials.password, staff[3])
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    token = create_access_token(staff[0])

    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        samesite="none",
        max_age=JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        path="/",
    )

    return {
        "message": "Login successful.",
        "staff": {
            "staff_user_id": staff[0],
            "full_name": staff[1],
            "email": staff[2],
            "role": staff[4],
        },
    }


@router.get("/me")
def get_logged_in_staff(
    current_staff: dict = Depends(get_current_staff),
):
    return {"staff": current_staff}


@router.post("/logout")
def logout(response: Response, request: Request):
    validate_request_origin(request)
    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
        samesite="none",
        path="/",
    )

    return {"message": "Logout successful."}
