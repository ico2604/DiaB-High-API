from fastapi import APIRouter, Depends, Body, HTTPException, status

from database.connection import get_async_session
from database.orm import User, HealthProfile
from sqlalchemy import select

from request import SignUpRequest, LoginRequest, HealthProfileCreateRequest
from response import UserResponse, LoginResponse, HealthProfileCreateResponse

from auth.password import hash_password, verify_password
from auth.jwt import create_access_token, verify_access_token, verify_user

router = APIRouter(tags=["User"])


@router.post(
    "/users",
    summary="회원가입 API",
    status_code=status.HTTP_201_CREATED,
    response_model=UserResponse,
)
async def signup_handler(
    body: SignUpRequest = Body(...),
    session=Depends(get_async_session),
):
    # email 중복 검사
    stmt = select(User).where(User.email == body.email)
    user = await session.scalar(stmt)
    if user:
        raise HTTPException(status_code=409, detail="email already exists")
    # 비밀번호 해싱(hashing)

    new_user = User(
        email=body.email, password_hash=hash_password(plain_password=body.password)
    )
    # 새로운 유저 데이터 추가
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)  # 데이터베이스에서 id랑 create_at 읽어옴
    return new_user


@router.post(
    "/users/login",
    summary="로그인 API",
    status_code=status.HTTP_200_OK,
    response_model=LoginResponse,
)
async def login_handler(
    body: LoginRequest = Body(...), session=Depends(get_async_session)
):
    # 1. email로 사용자 조회
    stmt = select(User).where(User.email == body.email)
    user: User | None = await session.scalar(stmt)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="user not found"
        )
    # 2. body.password & user.password_hash 비교
    verified = verify_password(
        plain_password=body.password, hash_password=user.password_hash
    )
    if not verified:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="unauthorized"
        )
    # 3. 사용자를 식별할 수 있는 JWT 발급
    access_token = create_access_token(user_id=user.id)
    return {"access_token": access_token}


@router.delete("/users", summary="회원탈퇴 API", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int = Depends(verify_user),
    session=Depends(get_async_session),
):
    stmt = select(User).where(User.id == user_id)
    user: User | None = await session.scalar(stmt)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="user not found"
        )
    # 1. hard delete : 물리적 삭제
    # await session.delete(user)
    # await session.commit()

    # 2. soft delete : 실제로 삭제 하지 않고 개인정보 마스킹
    user.soft_delete()
    await session.commit()

    return


@router.post(
    "/health-profiles",
    summary="건강 프로필 생성 API",
    status_code=status.HTTP_201_CREATED,
    response_model=HealthProfileCreateResponse,
)
async def create_health_profile_handler(
    user_id: int = Depends(verify_user),
    body: HealthProfileCreateRequest = Body(...),
    session=Depends(get_async_session),
):
    # 1. HealthProfile 중복 검사
    stmt = select(HealthProfile).where(HealthProfile.user_id == user_id)
    existing = await session.scalar(stmt)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="health profile already exists",
        )
    # 2. HealthProfile 객체 생성
    profile_data = body.model_dump()
    new_profile = HealthProfile(user_id=user_id, **profile_data)

    # 3. DB 저장
    session.add(new_profile)
    await session.commit()
    await session.refresh(new_profile)
    return new_profile
