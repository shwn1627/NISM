import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.identity import analyze_identity


def source_record(source_id="release"):
    return {
        "id": source_id,
        "title": "Official announcement",
        "url": "https://example.invalid/announcement",
        "source_type": "official_website",
        "date_checked": "2026-01-15",
    }


def reference(name, verified=None, contradicted=None, aliases=None, sources=None):
    return {
        "name": name,
        "aliases": aliases or [],
        "official_website": None,
        "verified_claims": verified or [],
        "contradicted_claims": contradicted or [],
        "sources": sources or [source_record()],
    }


def claim(claim_type, target, source_id="release"):
    return {"type": claim_type, "target": target, "source_ids": [source_id]}


class IdentityAnalysisTests(unittest.TestCase):
    def analyze_with_references(self, text, references):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "references.json"
            path.write_text(json.dumps({"version": 1, "references": references}), encoding="utf-8")
            with patch("modules.identity.REFERENCES_PATH", path):
                return analyze_identity(text)

    def test_empty_text_does_not_run(self):
        result = self.analyze_with_references("", [])
        self.assertEqual(result["status"], "not_run")
        self.assertIsNone(result["risk"])

    def test_person_mentioned_without_claim_is_not_an_endorsement(self):
        result = self.analyze_with_references(
            "Asha Rao attended the event.", [reference("Asha Rao")]
        )
        self.assertEqual(result["status"], "not_run")
        self.assertIn("name alone is not evidence", result["indicators"][0])

    def test_matching_claim_is_verified_without_verifying_another_claim(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund and recommends Other Fund.",
            [reference("Asha Rao", verified=[claim("endorsement", "Example Fund")])],
        )
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["matches"][0]["claims"][0]["status"], "verified")
        self.assertEqual(result["matches"][0]["claims"][1]["status"], "unverified")
        self.assertEqual(result["sources"][0]["title"], "Official announcement")

    def test_claim_without_support_is_unverified(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund.", [reference("Asha Rao")]
        )
        self.assertEqual(result["status"], "unverified")
        self.assertGreater(result["risk"], 0)

    def test_malformed_source_is_not_used_to_verify_claim(self):
        broken_source = {
            "id": "release",
            "title": "Missing traceable URL",
            "url": "not-a-url",
            "source_type": "official_website",
            "date_checked": "2026-01-15",
        }
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund.",
            [reference("Asha Rao", verified=[claim("endorsement", "Example Fund")],
                       sources=[broken_source])],
        )
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["sources"], [])

    def test_directly_contradicted_claim_is_inconsistent(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund.",
            [reference("Asha Rao", contradicted=[claim("endorsement", "Example Fund")])],
        )
        self.assertEqual(result["status"], "inconsistent")

    def test_multiple_people_are_scored_independently(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund. Mira Sen recommends Other Fund.",
            [
                reference("Asha Rao", verified=[claim("endorsement", "Example Fund")]),
                reference("Mira Sen"),
            ],
        )
        self.assertEqual(
            {match["name"]: match["status"] for match in result["matches"]},
            {"Asha Rao": "verified", "Mira Sen": "unverified"},
        )

    def test_multiple_claims_for_one_person_are_checked_separately(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund. Asha Rao recommends Other Fund.",
            [reference("Asha Rao", verified=[claim("endorsement", "Example Fund")])],
        )
        claims = result["matches"][0]["claims"]
        self.assertEqual([item["status"] for item in claims], ["verified", "unverified"])
        self.assertEqual(len(claims), 2)

    def test_unknown_person_is_not_matched_to_another_record(self):
        result = self.analyze_with_references(
            "Ravi Kumar endorses Example Fund.", [reference("Asha Rao")]
        )
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["matches"][0]["name"], "Ravi Kumar")
        self.assertEqual(result["matches"][0]["claims"][0]["sources"], [])

    def test_ambiguous_names_do_not_inherit_evidence(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund.",
            [
                reference("Asha Rao", verified=[claim("endorsement", "Example Fund")]),
                reference("Asha Rao"),
            ],
        )
        self.assertEqual(result["status"], "unverified")
        self.assertEqual(result["matches"][0]["claims"][0]["sources"], [])

    def test_empty_and_malformed_databases_do_not_report_safe(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "references.json"
            with patch("modules.identity.REFERENCES_PATH", path):
                path.write_text('{"version": 1, "references": []}', encoding="utf-8")
                empty_result = analyze_identity("Asha Rao endorses Example Fund.")
                path.write_text("not json", encoding="utf-8")
                malformed_result = analyze_identity("Asha Rao endorses Example Fund.")
        for result in (empty_result, malformed_result):
            self.assertEqual(result["status"], "not_run")
            self.assertIsNone(result["risk"])
            self.assertTrue(result["limitations"])

    def test_evidence_for_one_target_does_not_verify_another(self):
        result = self.analyze_with_references(
            "Asha Rao endorses Example Fund. Asha Rao endorses New Fund.",
            [reference("Asha Rao", verified=[claim("endorsement", "Example Fund")])],
        )
        claims = result["matches"][0]["claims"]
        self.assertEqual([item["status"] for item in claims], ["verified", "unverified"])
        self.assertEqual(claims[0]["sources"][0]["title"], "Official announcement")
        self.assertEqual(claims[1]["sources"], [])

    def test_reverse_endorsement_wording_is_detected(self):
        result = self.analyze_with_references(
            "Example Fund is endorsed by Asha Rao.",
            [reference("Asha Rao", verified=[claim("endorsement", "Example Fund")])],
        )
        self.assertEqual(result["status"], "verified")
        self.assertEqual(result["matches"][0]["claims"][0]["target"], "Example Fund")


if __name__ == "__main__":
    unittest.main()
