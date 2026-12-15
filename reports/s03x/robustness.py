"""Post-hoc sensitivity to case mix. Uses only saved outputs and the locked oracle."""
import json
from collections import Counter

from analyze import CONFIGS, HERE, KINDS, ORACLE_ALL, check_lock, detected, usable


def main():
    locked = check_lock()
    calls = {}
    for config in CONFIGS:
        rows = json.loads((HERE / f"glm-5.3_{config}.json").read_text())["cases"]
        if len(rows) != len(ORACLE_ALL) or {r["id"] for r in rows if usable(r)} != set(ORACLE_ALL):
            raise ValueError(f"Incomplete or duplicated cases in {config}")
        calls[config] = detected(rows)

    pos = {i: t["kind"] for i, t in ORACLE_ALL.items() if t["label"] == "positive"}
    neg = set(ORACLE_ALL) - pos.keys()
    if Counter(pos.values()) != Counter({k: 6 for k in KINDS}) or len(neg) != 21:
        raise ValueError("Unexpected S03x composition")
    result = {"oracle_locked_at": locked, "config_order": CONFIGS, "by_kind": {}}
    for kind in KINDS:
        inside = [i for i in pos if pos[i] == kind]
        outside = pos.keys() - set(inside)
        result["by_kind"][kind] = {
            "detected_of_6": [sum(c[i] for i in inside) for c in calls.values()],
            "remaining_of_36": [sum(c[i] for i in outside) for c in calls.values()],
        }
    for key, ids in (("detected_errors", pos), ("flagged_clean", neg)):
        masks = Counter("".join(str(int(c[i])) for c in calls.values()) for i in ids)
        result[key] = dict(sorted(masks.items()))
    (HERE / "robustness.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
