"""Synthetic run of the PR100 pilot kit in a temporary directory. No pilot data is written."""
import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PILOT = Path(__file__).parent / "pilot_pr100/pilot.py"


def run(*args, stdin=""):
    return subprocess.run([sys.executable, str(PILOT), *map(str, args)], input=stdin, text=True,
                          capture_output=True, check=True)


class PilotKitTest(unittest.TestCase):
    def test_build_session_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit = Path(tmp) / "kit"
            run("build", kit, "X", "Y")
            with open(kit / "coordinator/schedule.csv") as f:
                schedule = list(csv.DictReader(f))
            self.assertEqual(len(schedule), 24)
            for row in schedule[:2]:
                run("session", kit, row["session_id"], stdin="\nnone.py:1\nabstain\n\n")
            self.assertTrue(all(e["at"] for e in json.loads((kit / "logs" / f"{schedule[0]['session_id']}.json").read_text())["events"]))
            with self.assertRaises(subprocess.CalledProcessError):
                run("session", kit, schedule[0]["session_id"], stdin="\n")
            run("score", kit)
            result = json.loads((kit / "result.json").read_text())
            self.assertEqual(result["session_status"], {"complete": 2, "absent": 22})

    def test_score_rejects_edited_oracle(self):
        with tempfile.TemporaryDirectory() as tmp:
            kit = Path(tmp) / "kit"
            run("build", kit, "X", "Y")
            oracle = kit / "coordinator/oracle.csv"
            oracle.write_text(oracle.read_text().replace(",unmet,", ",met,", 1))
            with self.assertRaises(subprocess.CalledProcessError):
                run("score", kit)


if __name__ == "__main__":
    unittest.main()
