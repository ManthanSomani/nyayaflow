import json

from google import genai

from .config import settings
from .prediction import predict_case


def analyze_case(case: dict) -> dict:
    baseline = predict_case(case)
    if not settings.gemini_api_key:
        return {
            "settlementProbability": baseline["settlement_probability"],
            "delayRisk": baseline["delay_probability"],
            "predictedDuration": baseline["estimated_duration_minutes"],
            "odrReasoning": "Transparent rules baseline used because the optional AI service is not configured.",
            "suggestedMediatorProfile": "Mediator experienced in the selected matter type.",
            "source": "rules-baseline",
        }
    client = genai.Client(api_key=settings.gemini_api_key)
    prompt = f"Analyze this synthetic legal demo case for operational routing only, not a judicial decision. Return strict JSON with settlementProbability, delayRisk, predictedDuration, odrReasoning, suggestedMediatorProfile. Case: {json.dumps(case)}"
    response = client.models.generate_content(model=settings.gemini_model, contents=prompt)
    parsed = json.loads(response.text)
    parsed["source"] = "gemini"
    return parsed


def generate_agreement(case: dict, notes: str) -> dict:
    if not settings.gemini_api_key:
        text = f"MEDIATION SETTLEMENT DRAFT\n\nCase: {case['id']}\nParties: {case.get('petitioner')} and {case.get('respondent')}\n\nAgreed terms\n{notes or '[Terms to be completed by the mediator]'}\n\nThis portfolio-demo draft requires professional legal review before use."
        return {"text": text, "source": "template-fallback"}
    client = genai.Client(api_key=settings.gemini_api_key)
    response = client.models.generate_content(
        model=settings.gemini_model,
        contents=f"Draft a clearly labelled, non-binding mediation settlement template for this synthetic demo case: {json.dumps(case)}. Negotiated notes: {notes}. State that legal review is required.",
    )
    return {"text": response.text, "source": "gemini"}
