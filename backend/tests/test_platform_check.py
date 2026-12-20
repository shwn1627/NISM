import unittest

from modules.platform_check import analyze_platform, check_url


class PlatformCheckTests(unittest.TestCase):
    def test_missing_inputs_do_not_run(self):
        result = analyze_platform()
        self.assertEqual(result["status"], "not_run")
        self.assertIsNone(result["risk"])
        self.assertEqual(result["registration_check"]["stage_b_official_lookup"]["status"], "not_run")

    def test_valid_sebi_style_number_is_not_treated_as_verified(self):
        result = analyze_platform(registration_no="INH000000001")
        self.assertEqual(result["registration_check"]["stage_a_format"]["status"], "valid_format")
        self.assertEqual(result["registration_check"]["stage_b_official_lookup"]["status"], "not_run")
        self.assertEqual(result["registration_check"]["stage_c_entity_match"]["status"], "not_run")
        self.assertTrue(any("NOT been confirmed" in indicator for indicator in result["indicators"]))

    def test_invalid_registration_format_is_explicit(self):
        result = analyze_platform(registration_no="INH123")
        self.assertEqual(result["registration_check"]["stage_a_format"]["status"], "invalid_format")
        self.assertEqual(result["registration_check"]["stage_b_official_lookup"]["status"], "not_run")

    def test_non_https_alone_does_not_make_url_suspicious(self):
        flags, _, _, _ = check_url("http://unfamiliar.example")
        result = analyze_platform(url="http://unfamiliar.example")
        self.assertTrue(any("not HTTPS" in flag for flag in flags))
        self.assertEqual(result["status"], "not_verified")

    def test_unfamiliar_tld_alone_does_not_make_url_suspicious(self):
        result = analyze_platform(url="https://unfamiliar.xyz")
        self.assertEqual(result["status"], "not_verified")
        self.assertLess(result["risk"], 55)

    def test_known_official_domain_is_not_a_registry_verification(self):
        flags, _, _, is_official = check_url("https://www.sebi.gov.in")
        result = analyze_platform(url="https://www.sebi.gov.in")
        self.assertTrue(is_official)
        self.assertTrue(flags)
        self.assertEqual(result["status"], "not_verified")
        self.assertEqual(result["registration_check"]["stage_b_official_lookup"]["status"], "not_run")

    def test_lookalike_and_userinfo_structures_are_flagged_as_indicators(self):
        result = analyze_platform(url="https://sebi.gov.in@attacker.example")
        self.assertEqual(result["status"], "suspicious_indicators")
        self.assertTrue(any("user-info" in indicator for indicator in result["indicators"]))

    def test_lookalike_domain_is_flagged_without_claiming_live_verification(self):
        result = analyze_platform(url="http://sebi-india-invest.xyz")
        self.assertEqual(result["status"], "suspicious_indicators")
        self.assertTrue(any("resembles the official" in indicator for indicator in result["indicators"]))
        self.assertEqual(result["registration_check"]["stage_b_official_lookup"]["status"], "not_run")

    def test_malformed_url_is_reported_without_crashing(self):
        result = analyze_platform(url="https://[")
        self.assertEqual(result["status"], "not_verified")
        self.assertTrue(any("could not be parsed" in indicator for indicator in result["indicators"]))

    def test_non_web_scheme_is_not_parsed_as_a_verified_web_url(self):
        result = analyze_platform(url="ftp://example.com/fund")
        self.assertTrue(any("unsupported scheme" in indicator for indicator in result["indicators"]))
        self.assertEqual(result["status"], "not_verified")


if __name__ == "__main__":
    unittest.main()
