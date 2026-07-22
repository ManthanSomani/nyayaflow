from sqlalchemy import Boolean, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    id_number: Mapped[str] = mapped_column(String(80), unique=True, index=True)
    secret_salt: Mapped[str] = mapped_column(String(64))
    secret_hash: Mapped[str] = mapped_column(String(128))
    role: Mapped[str] = mapped_column(String(30), index=True)
    display_name: Mapped[str] = mapped_column(String(100))


class CourtCase(Base):
    __tablename__ = "court_cases"
    id: Mapped[str] = mapped_column(String(40), primary_key=True)
    case_type: Mapped[str] = mapped_column(String(30), index=True)
    description: Mapped[str] = mapped_column(Text)
    filing_year: Mapped[int] = mapped_column(Integer, index=True)
    age_days: Mapped[int] = mapped_column(Integer)
    claim_amount: Mapped[float] = mapped_column(Float)
    previous_adjournments: Mapped[int] = mapped_column(Integer, default=0)
    lawyer_reliability: Mapped[float] = mapped_column(Float, default=0.8)
    witness_required: Mapped[bool] = mapped_column(Boolean, default=False)
    police_report_pending: Mapped[bool] = mapped_column(Boolean, default=False)
    document_completeness: Mapped[float] = mapped_column(Float, default=0.8)
    status: Mapped[str] = mapped_column(String(40), index=True)
    petitioner: Mapped[str] = mapped_column(String(120))
    respondent: Mapped[str] = mapped_column(String(120))
    settlement_probability: Mapped[float] = mapped_column(Float)
    delay_probability: Mapped[float] = mapped_column(Float)
    estimated_duration_minutes: Mapped[int] = mapped_column(Integer)
    priority_score: Mapped[float] = mapped_column(Float, default=0)
