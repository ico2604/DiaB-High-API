from enum import StrEnum

from fastapi import APIRouter, Depends, Body, HTTPException, status, Query

from database.connection import get_async_session
from database.orm import User, HealthProfile, HealthRiskPrediction
from sqlalchemy import select

from request import HealthRiskPredictRequest
from response import HealthRiskPredictResponse

from auth.jwt import verify_user

from llm import predict_health_risk

from typing import List  # 상단에 추가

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
    stmt = select(HealthProfile).where(HealthProfile.user_id == user_id)
    profile = await session.scalar(stmt)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="health profile not found"
        )
    # 2. profile로 위험도 예측 -> OpenAI API
    model_version = "gpt-5-mini"
    risk_prediction = await predict_health_risk(
        profile=profile, model_version=model_version
    )
    # 3. 결과 저장
    new_prediction = HealthRiskPrediction(
        user_id=user_id,
        diabetes_probability=risk_prediction.diabetes_probability,
        hypertension_probability=risk_prediction.hypertension_probability,
        model_version=model_version,
    )
    session.add(new_prediction)
    await session.commit()
    await session.refresh(new_prediction)
    return new_prediction


class QuerySort(StrEnum):
    OLDEST = "oldest"
    LATEST = "latest"


@router.get(
    "/predictions",
    summary="내 건강위험 예측 결과 조회 API",
    status_code=status.HTTP_200_OK,
    response_model=List[HealthRiskPredictResponse],
)
async def get_my_risk_prediction_handler(
    sort: QuerySort = Query(QuerySort.OLDEST),
    user_id: int = Depends(verify_user),
    session=Depends(get_async_session),
):
    stmt = select(HealthRiskPrediction).where(HealthRiskPrediction.user_id == user_id)
    if sort == QuerySort.OLDEST:
        stmt = stmt.order_by(HealthRiskPrediction.id.desc())
    else:
        stmt = stmt.order_by(HealthRiskPrediction.id)
    result = await session.scalars(stmt)
    predictions = result.all()

    return predictions
