from datetime import datetime, time, timedelta

from .prediction import priority_score


def generate_schedule(cases: list[dict], schedule_date: datetime | None = None) -> list[dict]:
    day = (schedule_date or datetime.now()).date()
    cursor = datetime.combine(day, time(9, 30))
    end = datetime.combine(day, time(16, 30))
    scheduled: list[dict] = []

    ranked = sorted(cases, key=priority_score, reverse=True)
    for case in ranked:
        duration = max(5, min(int(case.get("estimatedDurationMinutes", 20)), 120))
        hearing_end = cursor + timedelta(minutes=duration)
        if hearing_end > end:
            continue
        scheduled.append({
            "id": f"HEAR-{case['id'].replace('/', '-')}", "caseId": case["id"],
            "caseTitle": f"{case['type'].upper()} - {case['id']}",
            "startTime": cursor.isoformat(), "endTime": hearing_end.isoformat(),
            "priorityScore": priority_score(case), "isBuffer": False,
            "delayProbability": case.get("delayProbability", 0),
        })
        cursor = hearing_end
        if case.get("delayProbability", 0) > 0.6 and cursor + timedelta(minutes=15) <= end:
            buffer_end = cursor + timedelta(minutes=15)
            scheduled.append({
                "id": f"BUFFER-{case['id'].replace('/', '-')}", "caseId": "BUFFER",
                "caseTitle": "Contingency Buffer", "startTime": cursor.isoformat(),
                "endTime": buffer_end.isoformat(), "priorityScore": 0,
                "isBuffer": True, "delayProbability": 0,
            })
            cursor = buffer_end
    return scheduled
