import email

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, EmailStr
from supabase_client import supabase

auth_router = APIRouter(prefix="/auth", tags=["Auth"])

class AuthCredentials(BaseModel):
    email: EmailStr
    password: str

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(payload: AuthCredentials):
    if len(payload.password) < 8:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Password must be at least 8 characters long")

    try:
        res = supabase.auth.sign_up({"email": payload.email, "password": payload.password})

        if not res:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Could not create user")

        return {
            "user": {
                "id": res.user.id,
                "email": res.user.email,
            },
            "access_token": res.session.access_token if res.session else None,
        }

    except Exception as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

@auth_router.post("/login", status_code=status.HTTP_200_OK)
async def login(payload: AuthCredentials):
    try:
        res = supabase.auth.sign_in_with_password({"email": payload.email, "password": payload.password})

        if not res.session or not res.user:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid email or password")

        return {
            "access_token": res.session.access_token,
            "token_type": "bearer",
            "user": {"id": res.user.id, "email": res.user.email},
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
