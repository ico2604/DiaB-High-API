from datetime import datetime
from sqlalchemy import String, DateTime, Integer, Float, Boolean, func, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(256), unique=True)
    password_hash: Mapped[str] = mapped_column(String(256))
    create_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class HealthProfile(Base):
    __tablename__ = "health_profile"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), unique=True)

    age: Mapped[int] = mapped_column(Integer)
    height_cm: Mapped[float] = mapped_column(Float)
    weight_kg: Mapped[float] = mapped_column(Float)
    smoking: Mapped[bool] = mapped_column(Boolean)
    exercise_per_week: Mapped[int] = mapped_column(Integer)


class HealthRiskPrediction(Base):
    __tablename__ = "health_risk_prediction"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), unique=True)
    # 당뇨병 위험도
    diabetes_probability: Mapped[float] = mapped_column(Float)
    # 고혈압 위험도
    hypertension_probability: Mapped[float] = mapped_column(Float)
    # 모델 버전
    model_version: Mapped[str] = mapped_column(String(50))
    create_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
