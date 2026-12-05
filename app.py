"""Flask web app for the symptom checker.

Project #57 - Manzi's 100 GitHub Projects Roadmap
"""
from __future__ import annotations

import os

from flask import Flask, jsonify, render_template, request

from triage import AGE_GROUPS, DISCLAIMER, SEVERITIES, SYMPTOMS, triage

app = Flask(__name__)


@app.get("/")
def index():
    return render_template(
        "index.html",
        symptoms=SYMPTOMS,
        severities=SEVERITIES,
        age_groups=AGE_GROUPS,
        disclaimer=DISCLAIMER,
    )


@app.get("/api/options")
def options():
    return jsonify(
        {
            "symptoms": [
                {"key": key, "label": value["label"], "red_flag": bool(value.get("red_flag"))}
                for key, value in SYMPTOMS.items()
            ],
            "severities": SEVERITIES,
            "age_groups": AGE_GROUPS,
            "disclaimer": DISCLAIMER,
        }
    )


@app.post("/api/triage")
def api_triage():
    data = request.get_json(silent=True) or {}
    symptoms = data.get("symptoms") or []
    if isinstance(symptoms, str):
        symptoms = [part for part in symptoms.split(",")]
    try:
        result = triage(
            symptoms,
            data.get("duration_days", 2),
            data.get("severity", "mild"),
            data.get("age_group", "adult"),
        )
    except ValueError as error:
        return jsonify({"error": str(error), "disclaimer": DISCLAIMER}), 400
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", "5000")))