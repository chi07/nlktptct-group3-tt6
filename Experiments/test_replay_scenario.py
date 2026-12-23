"""Schedule comparison tests using synthetic PRs only."""
import unittest

from prepare_human_pilot import assignments
from replay_scenario import schedule_distance


class ScheduleTest(unittest.TestCase):
    def setUp(self):
        self.prs = [dict(pr_id=str(i), ticket_ref=str(i), base_sha="0"*40,
                         head_sha=f"{i+1:040x}", language="Python", difficulty="low")
                    for i in range(12)]
        self.plan = [dict(r, order=str(r["order"]), started_at="ignored")
                     for r in assignments(self.prs, list("ZXWY"))]

    def test_row_order_and_extra_timestamp_do_not_matter(self):
        self.assertEqual(schedule_distance(self.prs, self.plan[::-1]), (24, 0))

    def test_balanced_swap_is_detected(self):
        a, b = self.plan[:2]
        for key in ("pr_id", "ticket_ref", "head_sha"):
            a[key], b[key] = b[key], a[key]
        self.assertEqual(schedule_distance(self.prs, self.plan), (24, 2))

    def test_duplicate_session_is_rejected(self):
        self.plan[0] = self.plan[1]
        with self.assertRaises(ValueError):
            schedule_distance(self.prs, self.plan)
