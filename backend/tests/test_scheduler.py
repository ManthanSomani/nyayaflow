from datetime import datetime

from app.scheduler import generate_schedule


def sample_case(identifier="1", duration=30, delay=0.2, age=100):
    return {
        "id": identifier, "type": "civil", "ageDays": age,
        "delayProbability": delay, "documentCompleteness": 0.8,
        "estimatedDurationMinutes": duration,
    }


def test_schedule_starts_at_nine_thirty():
    schedule = generate_schedule([sample_case()], datetime(2026, 7, 22))
    assert schedule[0]["startTime"].endswith("09:30:00")


def test_schedule_never_ends_after_four_thirty():
    schedule = generate_schedule([sample_case(str(i), 120) for i in range(10)], datetime(2026, 7, 22))
    assert all(item["endTime"] <= "2026-07-22T16:30:00" for item in schedule)


def test_high_delay_case_gets_buffer():
    schedule = generate_schedule([sample_case(delay=0.8)], datetime(2026, 7, 22))
    assert any(item["isBuffer"] for item in schedule)


def test_low_delay_case_does_not_get_buffer():
    schedule = generate_schedule([sample_case(delay=0.2)], datetime(2026, 7, 22))
    assert not any(item["isBuffer"] for item in schedule)


def test_higher_priority_case_is_scheduled_first():
    low = sample_case("low", age=20)
    high = sample_case("high", age=1200)
    schedule = generate_schedule([low, high], datetime(2026, 7, 22))
    assert schedule[0]["caseId"] == "high"


def test_invalid_short_duration_is_clamped():
    schedule = generate_schedule([sample_case(duration=0)], datetime(2026, 7, 22))
    assert schedule[0]["endTime"].endswith("09:35:00")
