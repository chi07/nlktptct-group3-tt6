"""Synthetic fixtures only. No records are written to the pilot dataset."""
import unittest

from prepare_human_pilot import assignments
from score_human_pilot import score


class PilotTest(unittest.TestCase):
    def setUp(self):
        prs = [dict(pr_id=str(i), base_sha="0"*40, head_sha=f"{i+1:040x}",
                    language="Python", ticket_ref=str(i), difficulty="low") for i in range(12)]
        self.plan = assignments(prs, list("WXYZ"))
        self.truth = [dict(pr_id=p["pr_id"], head_sha=p["head_sha"], criterion_id="c",
                           evidence_path="m.py", evidence_lines="2,4", locked_at="2026-12-14",
                           adjudicated_label="unmet") for p in prs]
        self.criteria = [dict(p, criterion_id="c", requirement_source="ticket",
                              assignment_group="family"+str(int(p["pr_id"]) % 2)) for p in prs]
        self.rows = []
        for r in self.plan:
            b = r["mode"] == "B"
            self.rows.append(dict(r, criterion_id="c", session_status="complete",
                                  locate_seconds="60" if b else "80", evidence_path="m.py",
                                  evidence_line="4", verdict="unmet" if b else "abstain",
                                  decision_before_check="met" if b else "",
                                  decision_after_check="unmet" if b else "",
                                  verifier_status="counterexample" if b else ""))

    def scored(self):
        return score(self.plan, self.rows, self.truth, self.criteria)

    def test_minimum_design_two_reviewers(self):
        prs = [dict(pr_id=str(i), base_sha="0"*40, head_sha=f"{i+1:040x}",
                    language="Python", ticket_ref=str(i), difficulty="low") for i in range(12)]
        plan = assignments(prs, ["X", "Y"])
        self.assertEqual(len(plan), 24)
        per_pr = {}
        for r in plan:
            per_pr.setdefault(r["pr_id"], []).append(r["mode"])
        self.assertTrue(all(sorted(m) == ["A", "B"] for m in per_pr.values()))
        self.assertEqual([r["mode"] for r in plan if r["reviewer_id"] == "X"][0], "A")
        self.assertEqual([r["mode"] for r in plan if r["reviewer_id"] == "Y"][0], "B")
        rows = [dict(r, criterion_id="c", session_status="complete",
                     locate_seconds="60" if r["mode"] == "B" else "80", evidence_path="m.py",
                     evidence_line="4", verdict="unmet" if r["mode"] == "B" else "abstain",
                     decision_before_check="met" if r["mode"] == "B" else "",
                     decision_after_check="unmet" if r["mode"] == "B" else "",
                     verifier_status="counterexample" if r["mode"] == "B" else "") for r in plan]
        result = score(plan, rows, self.truth, self.criteria)
        self.assertEqual(result["rq1_reduction"]["median"], .25)
        self.assertEqual(result["rq3_distinct"]["corrected"], 12)

    def test_three_reviewers_rejected(self):
        prs = [dict(pr_id=str(i), base_sha="0"*40, head_sha=f"{i+1:040x}",
                    language="Python", ticket_ref=str(i), difficulty="low") for i in range(12)]
        with self.assertRaises(ValueError):
            assignments(prs, ["X", "Y", "Z"])

    def test_paired(self):
        result = self.scored()
        self.assertEqual(result["rq1_reduction"]["median"], .25)
        self.assertEqual(result["rq2_mean_recall_delta"], 1)
        self.assertIsNone(result["criterion_counts"]["A"]["precision"])
        self.assertEqual(result["rq3_turns"]["corrected"], 24)
        self.assertEqual(result["rq3_distinct"]["corrected"], 12)

    def test_statuses(self):
        for r, status in zip(self.rows, ["absent", "tool_error", "timeout"]):
            r["session_status"] = status
        result = self.scored()["criterion_counts"]["A"]
        self.assertEqual((result["started"], result["eligible"], result["located"]), (23, 22, 21))
        self.assertEqual(result["fn"], 22)

    def test_pending(self):
        for t in self.truth[:3]:
            t["adjudicated_label"] = "pending"
        self.assertFalse(self.scored()["rq3_minimum_sample_met"])

    def test_missing_pair(self):
        self.rows[6].update(decision_after_check="", verifier_status="timeout")
        self.assertEqual(self.scored()["rq3_turns"]["corrected"], 23)

    def test_repeated_criterion(self):
        self.rows.append(self.rows[0])
        self.assertRaises(ValueError, self.scored)

    def test_missing_session(self):
        self.rows.pop()
        self.assertRaises(ValueError, self.scored)

    def test_wrong_sha(self):
        self.rows[0]["head_sha"] = "a"*40
        self.assertRaises(ValueError, self.scored)

    def test_bad_time(self):
        self.rows[0]["locate_seconds"] = "nan"
        self.assertRaises(ValueError, self.scored)

    def test_no_substitution_for_missing_primary(self):
        primary = min((row for row in self.rows if row["pr_id"] == "0" and row["mode"] == "B"),
                      key=lambda r: (r["order"], r["reviewer_id"]))
        primary["decision_after_check"] = ""
        result = self.scored()
        self.assertEqual(result["rq3_incomplete_pairs"], 1)
        self.assertEqual(result["rq3_n"], 11)

    def test_count_sessions_once_for_two_criteria(self):
        self.criteria.append(dict(self.criteria[0], criterion_id="c2"))
        self.truth.append(dict(self.truth[0], criterion_id="c2", adjudicated_label="met"))
        self.rows.extend([dict(row, criterion_id="c2") for row in self.rows if row["pr_id"] == "0"])
        result = self.scored()
        self.assertEqual(result["session_status"]["complete"], 48)
        self.assertEqual(result["criterion_counts"]["B"]["fp"], 2)
        self.assertEqual(result["rq3_distinct"]["worsened"], 1)

    def test_omitted_from_both_inputs(self):
        self.truth.pop()
        self.rows = [r for r in self.rows if r["pr_id"] != "11"]
        self.assertRaisesRegex(ValueError, "manifest", self.scored)

    def test_single_family(self):
        for row in self.criteria:
            row["assignment_group"] = "one"
        result = self.scored()
        self.assertEqual(result["rq2_recall_drop_family"]["one"], {"A": None, "B": None})
        self.assertEqual(set(result["rq1_drop_reviewer"].values()), {.25})
