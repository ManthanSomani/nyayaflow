import random
from datetime import datetime

from sqlalchemy.orm import Session

from .auth import hash_secret
from .config import settings
from .models import CourtCase, User
from .prediction import predict_case, priority_score

DEMO_USERS = [
    ("DEMO-CITIZEN", "Citizen", "Demo Citizen"),
    ("DEMO-LAWYER", "Lawyer", "Demo Advocate"),
    ("DEMO-MEDIATOR", "Mediator", "Demo Mediator"),
    ("DEMO-ARBITRATOR", "Arbitrator", "Demo Arbitrator"),
    ("DEMO-JUDGE", "Judge", "Demo Judge"),
]

CASE_DESCRIPTIONS = {
    "civil": "Property boundary dispute supported by municipal records.",
    "criminal": "Criminal trespass matter awaiting witness examination.",
    "family": "Maintenance and custody dispute referred for preliminary review.",
    "traffic": "Traffic collision matter involving public property damage.",
    "consumer": "Defective electronics complaint with invoice and service records.",
}


def seed_users(db: Session) -> None:
    if db.query(User).count(): return
    for id_number, role, display_name in DEMO_USERS:
        salt, secret_hash = hash_secret(settings.demo_login_secret)
        db.add(User(id_number=id_number, secret_salt=salt, secret_hash=secret_hash, role=role, display_name=display_name))
    db.commit()


def seed_cases(db: Session, replace: bool = False) -> None:
    if replace:
        db.query(CourtCase).delete(); db.commit()
    if db.query(CourtCase).count(): return
    rng = random.Random(42)
    case_types = list(CASE_DESCRIPTIONS)
    statuses = ["Filed", "Scheduled", "Mediation", "Listed for Hearing", "Arbitration"]
    year = datetime.now().year
    for index in range(25):
        case_type = case_types[index % len(case_types)]
        payload = {
            "type": case_type, "claimAmount": rng.randint(5_000, 900_000),
            "previousAdjournments": rng.randint(0, 8), "lawyerReliability": round(rng.uniform(0.45, 0.95), 2),
            "witnessRequired": rng.choice([True, False]), "policeReportPending": case_type == "criminal" and index % 3 == 0,
            "documentCompleteness": round(rng.uniform(0.55, 1), 2), "ageDays": rng.randint(30, 1400),
        }
        predicted = predict_case(payload)
        score_payload = {**payload, "delayProbability": predicted["delay_probability"]}
        db.add(CourtCase(
            id=f"NF/{year}/DL/{5001 + index}", case_type=case_type,
            description=CASE_DESCRIPTIONS[case_type], filing_year=year - payload["ageDays"] // 365,
            age_days=payload["ageDays"], claim_amount=payload["claimAmount"],
            previous_adjournments=payload["previousAdjournments"], lawyer_reliability=payload["lawyerReliability"],
            witness_required=payload["witnessRequired"], police_report_pending=payload["policeReportPending"],
            document_completeness=payload["documentCompleteness"], status=statuses[index % len(statuses)],
            petitioner=f"Demo Petitioner {index + 1}", respondent=f"Demo Respondent {index + 1}",
            settlement_probability=predicted["settlement_probability"], delay_probability=predicted["delay_probability"],
            estimated_duration_minutes=predicted["estimated_duration_minutes"], priority_score=priority_score(score_payload),
        ))
    db.commit()
