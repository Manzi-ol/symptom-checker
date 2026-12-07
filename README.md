# Symptom Checker

> Project #57 - [Manzi's 100 GitHub Projects Roadmap](https://github.com/Manzi-ol)

A small triage helper: tick your symptoms, add how long they have lasted, and get
a clear urgency level with next steps. Red-flag symptoms short-circuit to
emergency advice.

**This is not medical advice and cannot diagnose you.** It is an educational demo
that helps you decide how soon to contact a clinician. In an emergency, call your
local emergency number.

## Features

- 18 symptoms including six red flags
- Four urgency levels: emergency, urgent, routine, self-care
- Escalation for severe symptoms, long duration, infants and older adults
- Likely condition groups shown as context, never as a diagnosis
- "When to seek help" checklist on every result
- Disclaimer shown in the UI, the API response and the README
- JSON API plus a web UI

## Install and run

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## API

`GET /api/options` returns symptoms, severity levels and age groups.

`POST /api/triage`

```json
{
  "symptoms": ["fever", "cough"],
  "duration_days": 3,
  "severity": "moderate",
  "age_group": "adult"
}
```

Response:

```json
{
  "urgency": "routine",
  "label": "Routine appointment",
  "headline": "Contact a clinician within a few days.",
  "conditions": ["Cold or flu", "Infection"],
  "advice": ["..."],
  "when_to_seek_help": ["..."],
  "disclaimer": "This is not medical advice..."
}
```

## Test

```bash
python -m unittest -v
```

## Layout

| File | Purpose |
|------|---------|
| `triage.py` | Symptom data and urgency logic |
| `app.py` | Flask routes |
| `templates/index.html` | Checklist UI |
| `test_triage.py` | Tests |

---

Built by [Manzi](https://github.com/Manzi-ol) - Phase 3: AI-Powered.

## Deploy

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/Manzi-ol/symptom-checker)

The repo ships a `render.yaml` blueprint, a `Procfile`, and a `Dockerfile`, so it can run on any container host:

```bash
docker build -t symptom-checker .
docker run -p 8000:8000 -e PORT=8000 symptom-checker
```
