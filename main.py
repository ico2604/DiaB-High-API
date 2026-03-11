from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, Body, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from database.connection import async_engine, get_async_session
from sqlalchemy import select
from database.orm import Base, User, HealthProfile

from request import SignUpRequest, LoginRequest, HealthProfileCreateRequest
from response import UserResponse, LoginResponse, HealthProfileCreateResponse

from auth.password import hash_password, verify_password
from auth.jwt import create_access_token, verify_access_token, verify_user

from routers.user import router as user_router
from routers.prediction import router as prediction_router


@asynccontextmanager
async def lifespan(_):
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(user_router)
app.include_router(prediction_router)
