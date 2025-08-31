from fastapi import APIRouter, HTTPException, Depends, Response
from pydantic import BaseModel
from google.oauth2 import id_token
from google.auth.transport import requests
from utils.auth import get_current_user
from jose import jwt, JWTError
import os
from lib.db import get_db

from datetime import datetime, timedelta

ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7
APP_JWT_SECRET = os.environ.get("APP_JWT_SECRET", "supersecretkey")

router = APIRouter()

GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID")
APP_JWT_SECRET = os.environ.get("APP_JWT_SECRET", "supersecretkey")

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, APP_JWT_SECRET, algorithm="HS256")

def create_refresh_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, APP_JWT_SECRET, algorithm="HS256")

class TokenRequest(BaseModel):
    credential: str

@router.post("/google")
async def google_login(req: TokenRequest, response: Response, db = Depends(get_db)):
    try:
        idinfo = id_token.verify_oauth2_token(
            req.credential, requests.Request(), GOOGLE_CLIENT_ID
        )

        google_user_id = idinfo['sub']
        email = idinfo['email']
        name = idinfo.get('name')

        users_collection = db["users"]
        user = await users_collection.find_one({"google_id": google_user_id})
        if not user:
            user_doc = {"google_id": google_user_id, "email": email, "name": name}
            await users_collection.insert_one(user_doc)
            user = user_doc

        # Create tokens
        access_token = create_access_token({"user_id": google_user_id, "email": email})
        refresh_token = create_refresh_token({"user_id": google_user_id, "email": email})

        # Set refresh token in HttpOnly cookie
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            httponly=True,
            secure=True,
            samesite="strict",
            max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        )

        return {"token": access_token, "user": {"email": email, "name": name}}

    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid Google token")


class RefreshResponse(BaseModel):
    token: str

@router.post("/refresh", response_model=RefreshResponse)
async def refresh_token(response: Response, refresh_token: str = Depends(lambda request: request.cookies.get("refresh_token"))):
    if not refresh_token:
        raise HTTPException(status_code=401, detail="Missing refresh token")

    try:
        payload = jwt.decode(refresh_token, APP_JWT_SECRET, algorithms=["HS256"])
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")

        # Issue new tokens
        user_id = payload.get("user_id")
        email = payload.get("email")

        new_access = create_access_token({"user_id": user_id, "email": email})
        new_refresh = create_refresh_token({"user_id": user_id, "email": email})

        # Rotate refresh token cookie
        response.set_cookie(
            key="refresh_token",
            value=new_refresh,
            httponly=True,
            secure=True,
            samesite="strict",
            max_age=REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60
        )

        return {"token": new_access}

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")


@router.get("/profile")
async def profile(user = Depends(get_current_user)):
    return {"message": "Welcome!", "user": user}
