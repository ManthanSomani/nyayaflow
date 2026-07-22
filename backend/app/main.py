from contextlib import asynccontextmanager
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .ai import analyze_case, generate_agreement
from .auth import current_user, issue_token, require_roles, verify_secret
from .config import settings
from .database import Base, SessionLocal, engine, get_db
from .models import CourtCase, User
from .prediction import predict_case, priority_score
from .scheduler import generate_schedule
from .schemas import AgreementRequest, CaseCreate, CaseUpdate, LoginRequest
from .seed import seed_cases, seed_users


def serialize_case(case: CourtCase) -> dict:
    return {
        "id": case.id, "type": case.case_type, "description": case.description,
        "filingYear": case.filing_year, "ageDays": case.age_days,
        "claimAmount": case.claim_amount, "previousAdjournments": case.previous_adjournments,
        "lawyerExperienceYears": 0, "lawyerReliability": case.lawyer_reliability,
        "opposingLawyerReliability": 0.8, "witnessRequired": case.witness_required,
        "policeReportPending": case.police_report_pending,
        "documentCompleteness": case.document_completeness, "workloadToday": 50,
        "status": case.status, "petitioner": case.petitioner, "respondent": case.respondent,
        "settlementProbability": case.settlement_probability,
        "delayProbability": case.delay_probability,
        "estimatedDurationMinutes": case.estimated_duration_minutes,
        "priorityScore": case.priority_score,
    }


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.validate()
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_users(db); seed_cases(db)
    finally:
        db.close()
    yield


app = FastAPI(title="NyayaFlow API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins), allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH"], allow_headers=["Authorization", "Content-Type"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "nyayaflow-api", "dataMode": "deterministic-demo"}


@app.post("/api/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id_number == payload.id_number, User.role == payload.role).first()
    if not user or not verify_secret(payload.mobile, user.secret_salt, user.secret_hash):
        raise HTTPException(status_code=401, detail="The role, ID, or demo secret is invalid")
    return {
        "token": issue_token(user),
        "user": {"display_name": user.display_name, "role": user.role, "id_number": user.id_number},
    }


@app.get("/api/me")
def me(user: User = Depends(current_user)):
    return {"display_name": user.display_name, "role": user.role, "id_number": user.id_number}


@app.get("/api/cases")
def list_cases(
    status: str | None = Query(default=None),
    db: Session = Depends(get_db), _user: User = Depends(current_user),
):
    query = db.query(CourtCase)
    if status: query = query.filter(CourtCase.status == status)
    return [serialize_case(case) for case in query.order_by(CourtCase.id).all()]


@app.post("/api/cases", status_code=201)
def create_case(
    payload: CaseCreate, db: Session = Depends(get_db),
    _user: User = Depends(require_roles("Citizen", "Lawyer", "Judge")),
):
    count = db.query(CourtCase).count()
    case_id = f"NF/{datetime.now().year}/DL/{6001 + count}"
    raw = payload.model_dump()
    predicted = predict_case(raw)
    raw_for_score = {**raw, "delayProbability": predicted["delay_probability"]}
    case = CourtCase(
        id=case_id, case_type=payload.type, description=payload.description,
        filing_year=payload.filingYear, age_days=payload.ageDays, claim_amount=payload.claimAmount,
        previous_adjournments=payload.previousAdjournments, lawyer_reliability=payload.lawyerReliability,
        witness_required=payload.witnessRequired, police_report_pending=payload.policeReportPending,
        document_completeness=payload.documentCompleteness, status=payload.status,
        petitioner=payload.petitioner, respondent=payload.respondent,
        settlement_probability=predicted["settlement_probability"],
        delay_probability=predicted["delay_probability"],
        estimated_duration_minutes=predicted["estimated_duration_minutes"],
        priority_score=priority_score(raw_for_score),
    )
    db.add(case); db.commit(); db.refresh(case)
    return serialize_case(case)


@app.patch("/api/cases/{case_id:path}")
def update_case(
    case_id: str, payload: CaseUpdate, db: Session = Depends(get_db),
    _user: User = Depends(require_roles("Judge", "Mediator", "Arbitrator")),
):
    case = db.get(CourtCase, case_id)
    if not case: raise HTTPException(status_code=404, detail="Case not found")
    case.status = payload.status; db.commit(); db.refresh(case)
    return serialize_case(case)


@app.post("/api/cases/reset")
def reset_cases(db: Session = Depends(get_db), _user: User = Depends(require_roles("Judge"))):
    seed_cases(db, replace=True)
    return {"status": "reset", "count": db.query(CourtCase).count()}


@app.post("/api/schedule")
def schedule(db: Session = Depends(get_db), _user: User = Depends(require_roles("Judge"))):
    cases = [serialize_case(case) for case in db.query(CourtCase).filter(CourtCase.status.in_(["Scheduled", "Listed for Hearing"])).all()]
    return generate_schedule(cases)


@app.post("/api/ai/analyze")
def ai_analyze(payload: dict, _user: User = Depends(current_user)):
    return analyze_case(payload)


@app.post("/api/ai/agreement")
def ai_agreement(payload: AgreementRequest, _user: User = Depends(require_roles("Lawyer", "Mediator"))):
    return generate_agreement(payload.case.model_dump(), payload.notes)
