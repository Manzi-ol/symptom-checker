import unittest

from app import app
from triage import AGE_GROUPS, DISCLAIMER, LEVELS, SYMPTOMS, triage


class TriageTests(unittest.TestCase):
    def test_chest_pain_is_emergency(self):
        result = triage(["chest_pain"], 0, "mild", "adult")
        self.assertEqual(result["urgency"], "emergency")
        self.assertIn("emergency", result["advice"][0].lower())

    def test_mild_cold_is_self_care(self):
        result = triage(["runny_nose", "sore_throat"], 2, "mild", "adult")
        self.assertEqual(result["urgency"], "self-care")
        self.assertIn("Common cold", result["conditions"])

    def test_fever_cough_is_routine(self):
        result = triage(["fever", "cough"], 3, "moderate", "adult")
        self.assertEqual(result["urgency"], "routine")

    def test_severe_symptom_escalates(self):
        result = triage(["headache"], 1, "severe", "adult")
        self.assertEqual(result["urgency"], "urgent")

    def test_long_duration_escalates(self):
        result = triage(["cough"], 21, "mild", "adult")
        self.assertEqual(result["urgency"], "urgent")

    def test_infant_escalates(self):
        result = triage(["fever"], 1, "mild", "infant")
        self.assertEqual(result["urgency"], "urgent")

    def test_escalation_never_invents_emergency(self):
        result = triage(["fever"], 30, "severe", "older_adult")
        self.assertEqual(result["urgency"], "urgent")

    def test_red_flag_always_wins(self):
        result = triage(["runny_nose", "difficulty_breathing"], 1, "mild", "adult")
        self.assertEqual(result["urgency"], "emergency")

    def test_unknown_symptom_rejected(self):
        with self.assertRaises(ValueError):
            triage(["wings"], 1)

    def test_empty_symptoms_rejected(self):
        with self.assertRaises(ValueError):
            triage([], 1)

    def test_bad_severity_rejected(self):
        with self.assertRaises(ValueError):
            triage(["cough"], 1, "extreme")

    def test_bad_age_group_rejected(self):
        with self.assertRaises(ValueError):
            triage(["cough"], 1, "mild", "teen")

    def test_disclaimer_always_returned(self):
        result = triage(["headache"], 1)
        self.assertEqual(result["disclaimer"], DISCLAIMER)
        self.assertIn("not medical advice", result["disclaimer"].lower())

    def test_levels_are_ordered(self):
        self.assertEqual(LEVELS[0], "self-care")
        self.assertEqual(LEVELS[-1], "emergency")

    def test_every_symptom_has_conditions(self):
        for key, symptom in SYMPTOMS.items():
            self.assertTrue(symptom["conditions"], key)
        self.assertEqual(set(AGE_GROUPS), {"infant", "child", "adult", "older_adult"})


class TriageApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_index_loads_with_disclaimer(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Symptom Checker", response.data)
        self.assertIn(b"not medical advice", response.data)

    def test_options(self):
        data = self.client.get("/api/options").get_json()
        self.assertEqual(data["disclaimer"], DISCLAIMER)
        self.assertTrue(any(item["red_flag"] for item in data["symptoms"]))

    def test_triage_endpoint(self):
        response = self.client.post(
            "/api/triage",
            json={"symptoms": ["chest_pain"], "duration_days": 0},
        )
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data["urgency"], "emergency")
        self.assertEqual(data["disclaimer"], DISCLAIMER)

    def test_validation_includes_disclaimer(self):
        response = self.client.post("/api/triage", json={"symptoms": []})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["disclaimer"], DISCLAIMER)


if __name__ == "__main__":
    unittest.main()