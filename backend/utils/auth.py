from fastapi import Depends, HTTPException, Cookie
from jose import jwt, JWTError
import os

APP_JWT_SECRET = os.environ.get("APP_JWT_SECRET", "supersecretkey")

async def get_current_user(token: str = Cookie(None)):
    if not token:
        raise HTTPException(status_code=401, detail="Missing token")
    try:
        payload = jwt.decode(token, APP_JWT_SECRET, algorithms=["HS256"])
        return {"user_id": payload["user_id"], "email": payload["email"]}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
