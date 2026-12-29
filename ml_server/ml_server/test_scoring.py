import unittest
from unittest.mock import patch

import app


class AlwaysPhishingModel:
    feature_names_in_ = [
        "url_length",
        "domain_length",
        "path_length",
        "count_dot",
        "count_hyphen",
        "count_slash",
        "count_at",
        "https_token",
        "has_ip",
    ]

    def predict_proba(self, _features):
        return [[0.0, 1.0]]


class RiskScoreConsistencyTests(unittest.TestCase):
    def test_all_positive_checks_have_zero_risk(self):
        result = app.engine.predict("https://example.com/")

        self.assertEqual(result["status"], "SAFE")
        self.assertEqual(result["risk_score"], 0)
        self.assertTrue(result["risk_reasons"])
        self.assertTrue(all(reason.startswith("[+]") for reason in result["risk_reasons"]))

    def test_model_cannot_make_a_single_warning_score_one_hundred(self):
        with (
            patch.object(app.engine, "model", AlwaysPhishingModel()),
            patch.object(app.engine, "model_type", "random_forest"),
            patch.object(app.engine, "model_dict", None),
        ):
            result = app.engine.predict("https://ordinary-company.com/verify-now")

        self.assertLess(result["risk_score"], 100)
        self.assertLess(result["risk_score"], 70)
        self.assertEqual(result["status"], "SUSPICIOUS")
        self.assertTrue(any("phishing keyword" in reason.lower() for reason in result["risk_reasons"]))

    def test_reported_url_has_visible_failed_checks_and_is_not_one_hundred(self):
        result = app.engine.predict("http://netflix-billing-issue.top/verify-now")

        self.assertLess(result["risk_score"], 100)
        self.assertTrue(any(".top" in reason for reason in result["risk_reasons"]))
        self.assertTrue(any("phishing keyword" in reason.lower() for reason in result["risk_reasons"]))


if __name__ == "__main__":
    unittest.main()
