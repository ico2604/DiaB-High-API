from pydantic import BaseModel, computed_field
from datetime import datetime, timezone, timedelta


class UserResponse(BaseModel):
    id: int
    email: str
    create_at: datetime


class LoginResponse(BaseModel):
    access_token: str


class HealthProfileCreateResponse(BaseModel):
    id: int
    user_id: int
    age: int
    height_cm: float
    weight_kg: float
    smoking: bool
    exercise_per_week: int


class HealthRiskPredictResponse(BaseModel):
    id: int
    user_id: int
    diabetes_probability: float
    hypertension_probability: float
    model_version: str
    create_at: datetime
