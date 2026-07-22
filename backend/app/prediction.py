CASE_TYPES = {"civil", "criminal", "family", "traffic", "consumer"}


def predict_case(case: dict) -> dict:
    """Transparent deterministic baseline; not a trained legal decision model."""
    case_type = case.get("type", "civil")
    claim = float(case.get("claimAmount", 0))
    adjournments = int(case.get("previousAdjournments", 0))
    reliability = float(case.get("lawyerReliability", 0.8))
    completeness = float(case.get("documentCompleteness", 0.8))
    witness = bool(case.get("witnessRequired", False))
    police_pending = bool(case.get("policeReportPending", False))

    settlement = 0.25
    if case_type in {"civil", "family", "consumer"}: settlement += 0.35
    if claim < 100_000: settlement += 0.15
    settlement += (completeness - 0.5) * 0.2

    delay = 0.1 + min(adjournments / 20, 0.35) + (1 - reliability) * 0.3
    if witness: delay += 0.15
    if police_pending: delay += 0.2

    duration = 45 if case_type == "criminal" else 25
    if witness: duration += 15
    if completeness < 0.6: duration += 10

    return {
        "settlement_probability": round(max(0.05, min(0.95, settlement)), 2),
        "delay_probability": round(max(0.05, min(0.95, delay)), 2),
        "estimated_duration_minutes": duration,
    }


def priority_score(case: dict) -> float:
    age = min(float(case.get("ageDays", 0)) / 1500, 1)
    delay = float(case.get("delayProbability", 0))
    completeness = float(case.get("documentCompleteness", 0))
    urgency = 1 if case.get("type") == "criminal" else 0.5
    return round((age * 0.4 + (1 - delay) * 0.25 + completeness * 0.2 + urgency * 0.15) * 100, 2)
