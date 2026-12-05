"""Rule-based symptom triage.

Project #57 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

DISCLAIMER = (
    "This is not medical advice, a diagnosis, or a substitute for professional care. "
    "If you are worried, contact a qualified clinician. In an emergency, call your "
    "local emergency number immediately."
)

LEVELS = ["self-care", "routine", "urgent", "emergency"]

LABELS = {
    "self-care": "Self-care",
    "routine": "Routine appointment",
    "urgent": "Urgent care",
    "emergency": "Emergency",
}

HEADLINES = {
    "self-care": "Rest, fluids and monitor at home.",
    "routine": "Contact a clinician within a few days.",
    "urgent": "Contact a doctor or urgent care within 24 hours.",
    "emergency": "Get emergency help now.",
}

ADVICE = {
    "self-care": [
        "Rest and drink fluids regularly.",
        "Monitor your temperature and symptoms twice a day.",
        "Seek care if you develop any red-flag symptom.",
    ],
    "routine": [
        "Book an appointment with your usual clinician.",
        "Write down when symptoms started and what makes them better or worse.",
        "Go to urgent care if symptoms get much worse before the appointment.",
    ],
    "urgent": [
        "Contact a doctor or urgent care service within 24 hours.",
        "Do not drive yourself if you feel faint or very unwell.",
        "Bring a list of medicines and allergies.",
    ],
    "emergency": [
        "Call your local emergency number now.",
        "Do not drive yourself; ask someone to stay with you.",
        "Unlock the door and keep your phone nearby for responders.",
    ],
}

WHEN_TO_SEEK_HELP = [
    "Chest pain or pressure",
    "Difficulty breathing or blue lips",
    "Severe bleeding that will not stop",
    "Fainting, confusion or sudden weakness on one side",
    "A stiff neck with fever, or a rash that does not fade under pressure",
]

SYMPTOMS = {
    "runny_nose": {"label": "Runny or blocked nose", "level": "self-care", "conditions": ["Common cold", "Allergies"]},
    "sore_throat": {"label": "Sore throat", "level": "self-care", "conditions": ["Viral pharyngitis", "Strep throat"]},
    "cough": {"label": "Cough", "level": "routine", "conditions": ["Cold or flu", "Bronchitis"]},
    "fever": {"label": "Fever", "level": "routine", "conditions": ["Infection", "Flu"]},
    "headache": {"label": "Headache", "level": "routine", "conditions": ["Tension headache", "Migraine"]},
    "fatigue": {"label": "Unusual tiredness", "level": "routine", "conditions": ["Viral illness", "Anaemia"]},
    "nausea": {"label": "Nausea or vomiting", "level": "routine", "conditions": ["Gastroenteritis", "Food poisoning"]},
    "diarrhea": {"label": "Diarrhoea", "level": "routine", "conditions": ["Gastroenteritis", "Food poisoning"]},
    "abdominal_pain": {"label": "Abdominal pain", "level": "routine", "conditions": ["Gastritis", "Gastroenteritis"]},
    "rash": {"label": "New rash", "level": "routine", "conditions": ["Contact dermatitis", "Viral rash"]},
    "back_pain": {"label": "Back pain", "level": "self-care", "conditions": ["Muscle strain"]},
    "dizziness": {"label": "Dizziness", "level": "routine", "conditions": ["Dehydration", "Low blood pressure"]},
    "chest_pain": {"label": "Chest pain or pressure", "level": "emergency", "conditions": ["Possible cardiac event"], "red_flag": True},
    "difficulty_breathing": {"label": "Difficulty breathing", "level": "emergency", "conditions": ["Respiratory emergency"], "red_flag": True},
    "severe_bleeding": {"label": "Severe bleeding", "level": "emergency", "conditions": ["Major injury"], "red_flag": True},
    "fainting": {"label": "Fainting or loss of consciousness", "level": "emergency", "conditions": ["Syncope", "Cardiac event"], "red_flag": True},
    "sudden_weakness": {"label": "Sudden weakness or numbness", "level": "emergency", "conditions": ["Possible stroke"], "red_flag": True},
    "confusion": {"label": "New confusion", "level": "emergency", "conditions": ["Delirium", "Infection"], "red_flag": True},
}

SEVERITIES = ["mild", "moderate", "severe"]
AGE_GROUPS = ["infant", "child", "adult", "older_adult"]


def _escalate(level, steps=1):
    index = min(len(LEVELS) - 1, LEVELS.index(level) + steps)
    return LEVELS[index]


def triage(symptoms, duration_days=2, severity="mild", age_group="adult"):
    """Return an urgency assessment for a set of symptoms."""
    if not isinstance(symptoms, list) or not symptoms:
        raise ValueError("Select at least one symptom.")
    keys = []
    for item in symptoms:
        key = str(item).strip().lower()
        if key and key not in keys:
            keys.append(key)
    unknown = [key for key in keys if key not in SYMPTOMS]
    if unknown:
        raise ValueError("Unknown symptom(s): " + ", ".join(unknown) + ".")

    severity = str(severity or "mild").lower()
    if severity not in SEVERITIES:
        raise ValueError("Severity must be mild, moderate or severe.")
    age_group = str(age_group or "adult").lower()
    if age_group not in AGE_GROUPS:
        raise ValueError("Age group must be one of: " + ", ".join(AGE_GROUPS) + ".")
    try:
        duration = float(duration_days)
    except (TypeError, ValueError):
        raise ValueError("Duration must be a number of days.")
    if duration < 0 or duration > 365:
        raise ValueError("Duration must be between 0 and 365 days.")

    red_flags = [key for key in keys if SYMPTOMS[key].get("red_flag")]
    level = max((SYMPTOMS[key]["level"] for key in keys), key=LEVELS.index)

    if red_flags:
        level = "emergency"
    else:
        if severity == "severe":
            level = _escalate(level)
        if duration >= 14:
            level = _escalate(level)
        if age_group in ("infant", "older_adult"):
            level = _escalate(level)
        if level == "emergency" and not red_flags:
            level = "urgent"

    conditions = []
    for key in keys:
        for condition in SYMPTOMS[key]["conditions"]:
            if condition not in conditions:
                conditions.append(condition)

    reasons = ["You selected " + str(len(keys)) + " symptom(s)."]
    if red_flags:
        reasons.append("A red-flag symptom was selected: " + ", ".join(SYMPTOMS[k]["label"] for k in red_flags) + ".")
    if severity == "severe":
        reasons.append("Severity was marked as severe.")
    if duration >= 14:
        reasons.append("Symptoms have lasted 14 days or more.")
    if age_group in ("infant", "older_adult"):
        reasons.append("Age group has a lower threshold for escalation.")

    return {
        "urgency": level,
        "label": LABELS[level],
        "headline": HEADLINES[level],
        "conditions": conditions[:5],
        "reasons": reasons,
        "advice": ADVICE[level],
        "when_to_seek_help": WHEN_TO_SEEK_HELP,
        "disclaimer": DISCLAIMER,
        "duration_days": duration,
        "severity": severity,
        "age_group": age_group,
    }