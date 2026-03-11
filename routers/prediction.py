from fastapi import APIRouter, Depends, Body, HTTPException, status

from database.connection import get_async_session
from database.orm import User, HealthProfile, HealthRiskPrediction
from sqlalchemy import select

from request import HealthRiskPredictRequest
from response import HealthRiskPredictResponse

from auth.password import hash_password, verify_password
from auth.jwt import create_access_token, verify_access_token, verify_user

router = APIRouter(tags=["Prediction"])


@router.post(
    "/predictions",
    summary="당뇨병/고혈압 위험도 예측 API",
    status_code=status.HTTP_201_CREATED,
    response_model=HealthRiskPredictResponse,
)
async def risk_predict_handler(
    user_id: int = Depends(verify_user),
    session=Depends(get_async_session),
):
    # 1. HealthProfile 조회
    stmt = select(HealthRiskPrediction).where(HealthRiskPrediction.user_id == user_id)
    profile = await session.scalar(stmt)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="health profile not found"
        )
    # 2. profile로 위험도 예측 -> OpenAI API
    # 3. 결과 저장
    return
