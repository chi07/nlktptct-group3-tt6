"""Lock the S03x corpus and oracle before the first model run (write-once).

    python3 Experiments/s03x/lock_oracle.py

Writes Experiments/s03x/oracle_lock.json with the SHA-256 of the case and oracle files. The runner
(benchmark/run_resumable.py --corpus s03x|all) refuses to score if any hash differs. The lock is
never overwritten: changing the corpus after a run needs a new corpus name and a new lock.
"""

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "Code"
sys.path.insert(0, str(ROOT))

from benchmark.oracle_s03x import ORACLE_X  # noqa: E402
from benchmark.run_resumable import LOCK, LOCKED  # noqa: E402


def main():
    if LOCK.exists():
        sys.exit(f"{LOCK} đã tồn tại; không ghi đè khóa oracle.")
    counts = Counter((v["kind"], v["label"]) for v in ORACLE_X.values())
    lock = {
        "locked_at": time.strftime("%Y-%m-%d %H:%M:%S %z"),
        "note": "Locked before any model saw cases_s03x.py. Prompts unchanged afterwards.",
        "cases": len(ORACLE_X),
        "per_kind": {f"{k}/{label}": n for (k, label), n in sorted(counts.items())},
        "sha256": {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in LOCKED},
    }
    LOCK.write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(lock, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
