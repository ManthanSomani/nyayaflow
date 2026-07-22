from app.prediction import predict_case, priority_score


def test_civil_small_claim_has_higher_settlement_baseline():
    civil = predict_case({"type": "civil", "claimAmount": 50_000, "documentCompleteness": 0.9})
    criminal = predict_case({"type": "criminal", "claimAmount": 500_000, "documentCompleteness": 0.9})
    assert civil["settlement_probability"] > criminal["settlement_probability"]


def test_witness_increases_delay_risk():
    base = {"type": "civil", "lawyerReliability": 0.8, "previousAdjournments": 0}
    assert predict_case({**base, "witnessRequired": True})["delay_probability"] > predict_case(base)["delay_probability"]


def test_probabilities_are_bounded():
    result = predict_case({"type": "civil", "previousAdjournments": 99, "lawyerReliability": 0})
    assert 0 <= result["settlement_probability"] <= 1
    assert 0 <= result["delay_probability"] <= 1


def test_priority_is_normalized_to_one_hundred():
    score = priority_score({"type": "criminal", "ageDays": 10_000, "delayProbability": 0, "documentCompleteness": 1})
    assert 0 <= score <= 100


def test_criminal_matter_gets_urgency_bonus():
    common = {"ageDays": 300, "delayProbability": 0.2, "documentCompleteness": 0.8}
    assert priority_score({**common, "type": "criminal"}) > priority_score({**common, "type": "civil"})
