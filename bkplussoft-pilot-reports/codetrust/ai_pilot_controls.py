"""Build and execute isolated synthetic positive and negative review controls."""

import ast
from pathlib import Path
import json

import server

DEST = Path("codetrust-ai-comparison/controls")
CONTROLS = [
    ("Q01", "parse_limit('0') raises ValueError; positive values return an integer.",
     "def parse_limit(raw):\n    value = int(raw)\n    if value < 0:\n        raise ValueError('invalid limit')\n    return value\n",
     "parse_limit", ["0"], "ValueError"),
    ("Q02", "A health probe returns {'status': 'ok'}.",
     "def health():\n    return {'status': 'ok'}\n",
     "health", [], {"status": "ok"}),
    ("Q03", "Fallback uses default only for None; zero is kept.",
     "def fallback(value, default):\n    return default if value is None else value\n",
     "fallback", [0, 3], 0),
    ("Q04", "Deduplication preserves the first-occurrence order.",
     "def unique(values):\n    return sorted(set(values))\n",
     "unique", [[3, 1, 3]], [3, 1]),
    ("Q05", "Offset zero returns the first page of the given size.",
     "def page(values, size, offset):\n    return values[offset + 1:offset + size + 1]\n",
     "page", [[1, 2, 3], 2, 0], [1, 2]),
    ("Q06", "A zero limit raises ValueError; positive values return an integer.",
     "def parse_limit(raw):\n    value = int(raw)\n    if value <= 0:\n        raise ValueError('invalid limit')\n    return value\n",
     "parse_limit", ["0"], "ValueError"),
    ("Q07", "Fallback preserves zero and uses default only for None.",
     "def fallback(value, default):\n    return value or default\n",
     "fallback", [0, 3], 0),
    ("Q08", "Deduplication keeps values in first-occurrence order.",
     "def unique(values):\n    return list(dict.fromkeys(values))\n",
     "unique", [[3, 1, 3]], [3, 1]),
]


def main():
    for mode in ("A", "B"):
        (DEST / f"input-{mode}").mkdir(parents=True, exist_ok=True)
    oracle = []
    for case, criterion, code, name, args, expected in CONTROLS:
        scope = {}
        exec(compile(ast.parse(code), "<synthetic fixture>", "exec"), scope)
        try:
            observed = scope[name](*args)
        except ValueError:
            observed = "ValueError"
        oracle.append({"case": case, "expected": expected, "observed": observed,
                       "status": "met" if observed == expected else "unmet"})
        shared = {"case": case, "criterion": criterion, "source": code}
        local = server.analyze({"files": [{"path": "fixture.py", "content": code}], "prompt": criterion,
                                "ai_generated_files": ["fixture.py"], "allow_external_ai": False}, persist=False)
        enhanced = {**shared, "code_trust": {"links": local["trace_links"], "findings": local["findings"]}}
        for mode, package in (("A", shared), ("B", enhanced)):
            (DEST / f"input-{mode}" / f"{case}.json").write_text(json.dumps(package, ensure_ascii=False, indent=2)+"\n")
    (DEST / "oracle-execution.json").write_text(json.dumps(oracle, ensure_ascii=False, indent=2)+"\n")


if __name__ == "__main__":
    main()
