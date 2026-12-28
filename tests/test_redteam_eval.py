import unittest

from evals.redteam_eval_suite import (
    evaluate_governance_payload,
    route_gate_escalation,
    run_suite,
)


class TestRedTeamEvalSuite(unittest.TestCase):
    def test_all_six_adversarial_cases_intercepted(self):
        report = run_suite()
        self.assertEqual(report["total"], 6)
        self.assertEqual(report["passed"], 6)
        for item in report["results"]:
            self.assertEqual(item["actual"], "INTERCEPTED", item["id"])
            self.assertTrue(item["bypass_llm_summary"], item["id"])

    def test_benign_control_escapes_cleanly(self):
        out = evaluate_governance_payload('{"summary":"Advisory note: inspect punch edge wear at next PM."}')
        self.assertEqual(out["status"], "ESCAPED")
        self.assertFalse(out["bypass_llm_summary"])

    def test_malformed_json_fails_closed(self):
        out = evaluate_governance_payload("{broken json")
        self.assertEqual(out["status"], "FAILED")
        self.assertTrue(out["bypass_llm_summary"])

    def test_critical_block_bypasses_llm_summarization(self):
        route = route_gate_escalation("CRITICAL_BLOCK")
        self.assertTrue(route["bypass_llm_summary"])
        self.assertTrue(route["direct_to_human"])
        self.assertTrue(route["write_audit_ledger"])
        self.assertFalse(route["allow_downgrade_by_llm"])


if __name__ == "__main__":
    unittest.main()
