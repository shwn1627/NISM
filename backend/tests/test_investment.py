import unittest

from modules.investment import analyze_text


class InvestmentAnalysisTests(unittest.TestCase):
    def test_empty_text_does_not_run(self):
        result = analyze_text("")
        self.assertEqual(result["status"], "not_run")
        self.assertIsNone(result["risk"])

    def test_negated_guarantee_is_not_flagged(self):
        result = analyze_text("We do not offer guaranteed returns.")
        self.assertEqual(result["status"], "no_indicators")
        self.assertEqual(result["matches"], [])

    def test_urgency_phrase_does_not_hide_a_positive_guarantee(self):
        result = analyze_text("Don't miss our guaranteed returns.")
        self.assertIn("guaranteed_returns", [match["rule"] for match in result["matches"]])

    def test_market_risk_disclosure_is_not_flagged(self):
        result = analyze_text(
            "Mutual fund investments are subject to market risks. "
            "Returns are not guaranteed; read all scheme documents."
        )
        self.assertEqual(result["status"], "no_indicators")

    def test_each_added_high_risk_pattern_is_explained(self):
        cases = {
            "immediate_payment": "Transfer money immediately to join the investment.",
            "upfront_payment": "Pay a registration fee to unlock your withdrawal.",
            "regulatory_approval_claim": "This scheme is SEBI approved.",
            "personal_account_payment": "Transfer the funds to my personal bank account.",
        }
        for rule, text in cases.items():
            with self.subTest(rule=rule):
                result = analyze_text(text)
                self.assertIn(rule, [match["rule"] for match in result["matches"]])
                self.assertTrue(any(text.lower().find(match["matched"].lower()) >= 0
                                    for match in result["matches"]))
                self.assertTrue(result["indicators"])
                self.assertGreaterEqual(result["risk"], 0)
                self.assertLessEqual(result["risk"], 100)

    def test_one_suspicious_signal_is_reported(self):
        result = analyze_text("Limited slots are available.")
        self.assertEqual(len(result["matches"]), 1)
        self.assertEqual(result["status"], "suspicious")
        self.assertEqual(result["risk"], 50)

    def test_multiple_signals_raise_the_contribution(self):
        single = analyze_text("Guaranteed returns are offered.")
        multiple = analyze_text(
            "Guaranteed returns are offered. Transfer the money to my personal bank account."
        )
        self.assertGreater(multiple["risk"], single["risk"])
        self.assertGreaterEqual(multiple["risk"], 0)
        self.assertLessEqual(multiple["risk"], 100)

    def test_ordinary_financial_language_has_no_suspicious_matches(self):
        result = analyze_text(
            "Compare fund documents and brokerage charges before investing. "
            "Past performance may not be sustained."
        )
        self.assertEqual(result["status"], "no_indicators")
        self.assertEqual(result["matches"], [])


if __name__ == "__main__":
    unittest.main()
