import jwt

from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from config import settings

SECRET_KEY = ""  # settings.JWT_SECRET_KEY
http_bearer = HTTPBearer()


# 토큰 생성
def create_access_token(user_id: int) -> str:
    payload = {
        "sub": str(user_id),
        "exp": datetime.now(timezone.utc) + timedelta(hours=24),  # 현재 시간부터 24시간
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


# 토큰 검증
def verify_access_token(access_token: str) -> dict:
    try:
        payload = jwt.decode(access_token, SECRET_KEY, algorithms=["HS256"])
    except jwt.DecodeError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid token"
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="token expired"
        )
    return payload


# 사용자 검증
def verify_user(
    auth_header: HTTPAuthorizationCredentials = Depends(http_bearer),
) -> int:
    access_token = auth_header.credentials
    payload = verify_access_token(access_token)
    user_id = payload["sub"]
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid payload"
        )
    return int(user_id)
