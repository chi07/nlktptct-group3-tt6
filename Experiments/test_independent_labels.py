import csv
import itertools
import tempfile
import unittest
from pathlib import Path

from independent_labels import compare
from pr100.matching import matches


class IndependentTest(unittest.TestCase):
    def test_pairs_against_exhaustive_search(self):
        def brute(a, b, d):
            if not a or not b:
                return 0
            scores = [brute(a[1:], b, d)]
            for i, n in enumerate(b):
                if abs(a[0] - n) <= d:
                    scores.append(1 + brute(a[1:], b[:i] + b[i+1:], d))
            return max(scores)

        sets = [s for n in range(5) for s in itertools.combinations(range(4), n)]
        for a, b, d in itertools.product(sets, sets, range(3)):
            self.assertEqual(matches([(0, "a", i) for i in a], [(0, "a", j) for j in b], d),
                             brute(a, b, d))
        self.assertEqual(matches([(1, "a", 1), (0, "b", 1)], [(0, "a", 1)], 2), 0)

    def test_agreement(self):
        with tempfile.TemporaryDirectory() as tmp:
            def sheet(alias, labels):
                path = Path(tmp) / (alias + ".csv")
                with path.open("w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["id", "reviewer", "decision", "reason", "date"])
                    for i, label in enumerate(labels):
                        writer.writerow([i, alias, label, "synthetic test", "2026-12-15"])
                return path
            a = sheet("a", ["yes", "no"] * 15)
            b = sheet("b", ["no", "yes"] * 15)
            self.assertEqual(compare("trace", a, b)["kappa"], -1)
            with self.assertRaises(ValueError):
                compare("trace", a, a)
            with self.assertRaises(ValueError):
                compare("trace", a, sheet("c", ["no"]))
            a, b = (sheet(alias, ["yes"] * 30) for alias in ("a", "b"))
            self.assertIsNone(compare("trace", a, b)["kappa"])
