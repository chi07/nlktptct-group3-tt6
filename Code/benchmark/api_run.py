"""S06 benchmark: precision/recall of the API verifier, per Python version, with ablations.

Ground truth comes from executing code, not from the KB:

1. Seeds (api_seeds.py) are correct programs. Each is executed on every interpreter; a seed must run clean.
2. Mutants are generated mechanically from the seeds. Generic operators touch every resolvable standard-library
   call (extra keyword, extra/missing positional argument, numeric literal -> -1/0, string literal -> ""/junk)
   and every ``with`` over such a call (unwrapped into a plain assignment). A short list of version swaps
   replaces a working API with one that changed between 3.10 and 3.13.
3. Every mutant is executed on every interpreter (``-I -S``, scratch directory). Its label for that version is
   ``error`` if it raises and the innermost frame in the module is the mutated line, ``warning`` if it only adds
   a DeprecationWarning/ResourceWarning, ``clean`` if it behaves like the seed, ``other`` otherwise
   (e.g. an assertion fails later); ``other`` is excluded from the metrics and counted separately.
4. The verifier sees only the mutant code and the target versions. A violation/warning on the mutated line for
   version v is a detection for v.

Usage from Code/:
    python3 -m benchmark.api_run --python 3.10=/usr/bin/python3.10 ... [--oracle-cache ../Experiments/s06_api_oracle.json]
The labels are written to the oracle cache so scoring can be repeated without re-executing.
"""

from __future__ import annotations

import argparse
import ast
import copy
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import apikb  # noqa: E402
from benchmark import api_seeds, api_seeds_heldout  # noqa: E402

SEED_SETS = {"dev": api_seeds.SEEDS, "heldout": api_seeds_heldout.SEEDS}
SEEDS = SEED_SETS["dev"]

REPORTS = HERE.parent.parent / "Experiments"
BASELINE_KB = HERE / "data" / "apikb_v1_main.json"

HARNESS = r'''
import gc, json, sys, traceback, warnings
sys.path.insert(0, ".")
out = {"outcome": "ok", "frame_line": None, "warnings": []}
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    try:
        import mod
        mod.run()
    except BaseException as exc:
        out["outcome"] = type(exc).__name__
        frames = [f for f in traceback.extract_tb(exc.__traceback__) if f.filename.endswith("mod.py")]
        out["frame_line"] = frames[-1].lineno if frames else None
    gc.collect()
for w in caught:
    if issubclass(w.category, (DeprecationWarning, PendingDeprecationWarning, FutureWarning, ResourceWarning)):
        out["warnings"].append([w.category.__name__, w.filename.endswith("mod.py"), w.lineno])
print(json.dumps(out))
'''

VERSION_SWAPS = [
    ("datetime.datetime.now(datetime.timezone.utc)", "datetime.datetime.utcnow()"),
    ("datetime.timezone.utc", "datetime.UTC"),
    ("collections.abc.Mapping", "collections.Mapping"),
    ("inspect.signature(func).parameters", "inspect.getargspec(func).args"),
    ("math.pow(27, 1 / 3)", "math.cbrt(27)"),
    ('shutil.rmtree("sorted", ignore_errors=True)', 'shutil.rmtree("sorted", onexc=None)'),
    ("random.shuffle(deck)", "random.shuffle(deck, random.random)"),
    ("json.loads(text)", 'json.loads(text, encoding="utf-8")'),
    ('re.sub(r"\\D", "", text, count=0)', 're.sub(r"\\D", "", text, 0)'),
    ('re.split(r"\\s*[,;]\\s*", line, maxsplit=2)', 're.split(r"\\s*[,;]\\s*", line, 2)'),
    ("statistics.mean(scores)", "statistics.fmean(scores, weights=None)"),
]


# --------------------------------------------------------------------------- mutants

def _stdlib_calls(tree: ast.Module):
    aliases, shadowed = apikb._aliases(tree), apikb._shadowed(tree)
    run_nodes = {id(n) for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "run" for n in ast.walk(f)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and id(node) not in run_nodes and node.lineno == node.end_lineno:
            name = apikb._qualname(node.func, aliases, shadowed)
            if name and apikb._is_stdlib(name):
                yield name, node


def _replace_segment(source: str, node: ast.AST, text: str) -> str:
    lines = source.splitlines(keepends=True)
    line = lines[node.lineno - 1]
    lines[node.lineno - 1] = line[:node.col_offset] + text + line[node.end_col_offset:]
    return "".join(lines)


def _first_literal(call: ast.Call, kind: type):
    for holder, attr, value in [(call.args, i, a) for i, a in enumerate(call.args)] + [(k, "value", k.value) for k in call.keywords]:
        if isinstance(value, ast.Constant) and type(value.value) is kind:
            return holder, attr
    return None


def mutants(seeds=None):
    out = []
    for seed_id, raw in (seeds or SEEDS).items():
        source = raw.lstrip("\n")
        tree = ast.parse(source)
        for name, call in _stdlib_calls(tree):
            ops = {}
            c = copy.deepcopy(call)
            c.keywords.append(ast.keyword(arg="bogus_flag", value=ast.Constant(True)))
            ops["bogus_keyword"] = c
            if not any(isinstance(a, ast.Starred) for a in call.args):
                c = copy.deepcopy(call)
                c.args.append(ast.Constant(None))
                ops["extra_positional"] = c
                if call.args:
                    c = copy.deepcopy(call)
                    c.args.pop()
                    ops["drop_positional"] = c
            for op, kind, value in (("literal_negative", int, -1), ("literal_zero", int, 0),
                                    ("literal_empty", str, ""), ("literal_junk", str, "?(")):
                c = copy.deepcopy(call)
                spot = _first_literal(c, kind)
                if spot:
                    holder, attr = spot
                    if isinstance(holder, list):
                        holder[attr] = ast.Constant(value)
                    else:
                        setattr(holder, attr, ast.Constant(value))
                    ops[op] = c
            for op, node in ops.items():
                code = _replace_segment(source, call, ast.unparse(node))
                out.append({"id": f"{seed_id}:{call.lineno}:{call.col_offset}:{op}", "seed": seed_id, "op": op,
                            "group": "generic", "api": name, "line": call.lineno, "code": code})
        for node in ast.walk(tree):
            if isinstance(node, ast.With) and len(node.items) == 1 and isinstance(node.items[0].optional_vars, ast.Name):
                item = node.items[0]
                if not isinstance(item.context_expr, ast.Call):
                    continue
                name = apikb._qualname(item.context_expr.func, apikb._aliases(tree), apikb._shadowed(tree))
                if not (name and apikb._is_stdlib(name)):
                    continue
                lines = source.splitlines(keepends=True)
                indent = lines[node.lineno - 1][:len(lines[node.lineno - 1]) - len(lines[node.lineno - 1].lstrip())]
                header = f"{indent}{item.optional_vars.id} = {ast.unparse(item.context_expr)}\n"
                body = [ln[4:] if ln.startswith(indent + "    ") else ln for ln in lines[node.body[0].lineno - 1:node.end_lineno]]
                code = "".join(lines[:node.lineno - 1] + [header] + body + lines[node.end_lineno:])
                out.append({"id": f"{seed_id}:{node.lineno}:with", "seed": seed_id, "op": "unwrap_with", "group": "generic",
                            "api": name, "line": node.lineno, "code": code})
        for before, after in VERSION_SWAPS:
            if before in source:
                line = source[:source.index(before)].count("\n") + 1
                out.append({"id": f"{seed_id}:{line}:swap:{after.split('(')[0]}", "seed": seed_id, "op": "version_swap",
                            "group": "version", "api": after.split("(")[0], "line": line, "code": source.replace(before, after, 1)})
    return out


# --------------------------------------------------------------------------- execution oracle

def execute(exe: str, code: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "mod.py").write_text(code, encoding="utf-8")
        try:
            proc = subprocess.run([exe, "-I", "-S", "-c", HARNESS], cwd=tmp, capture_output=True, text=True, timeout=20)
        except subprocess.TimeoutExpired:
            return {"outcome": "Timeout", "frame_line": None, "warnings": []}
    if proc.returncode or not proc.stdout.strip():
        return {"outcome": "HarnessError", "frame_line": None, "warnings": [], "stderr": proc.stderr[-500:]}
    return json.loads(proc.stdout.strip().splitlines()[-1])


def label(run: dict, base: dict, line: int) -> str:
    if run["outcome"] != "ok":
        return "error" if run["frame_line"] == line else "other"
    new = [w for w in run["warnings"] if w not in base["warnings"]]
    if any(cat == "ResourceWarning" or (in_mod and ln == line) for cat, in_mod, ln in new):
        return "warning"
    return "clean" if not new else "other"


def build_oracle(pythons: dict[str, str], cases: list[dict], seeds=None) -> dict:
    baseline: dict[str, dict] = {}
    for seed_id, raw in (seeds or SEEDS).items():
        for version, exe in pythons.items():
            result = execute(exe, raw.lstrip("\n"))
            if result["outcome"] != "ok" or result["warnings"]:
                raise RuntimeError(f"seed {seed_id} is not clean on {version}: {result}")
            baseline[f"{seed_id}@{version}"] = result
    jobs = [(c, v, exe) for c in cases for v, exe in pythons.items()]
    with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 2))) as pool:
        runs = list(pool.map(lambda job: execute(job[2], job[0]["code"]), jobs))
    labels: dict[str, dict[str, str]] = {}
    for (case, version, _), result in zip(jobs, runs):
        labels.setdefault(case["id"], {})[version] = label(result, baseline[f"{case['seed']}@{version}"], case["line"])
    return {"pythons": sorted(pythons, key=apikb._vkey), "labels": labels}


# --------------------------------------------------------------------------- scoring

def strip_versions(kb: dict) -> dict:
    """Ablation: the same entries as seen from one interpreter (3.13), with no version facts."""
    kb = copy.deepcopy(kb)
    for entry in kb["entries"]:
        for key in ("added_in", "removed_in", "deprecated_in", "removed_params", "added_params", "deprecated_params", "import_warning_from"):
            entry.pop(key, None)
        entry["rules"] = [r for r in entry["rules"] if r["kind"] != "positional_deprecated"]
        for r in entry["rules"]:
            r.pop("since", None)
        if entry.get("params") is not None:
            entry["params"] = [{k: v for k, v in p.items() if k not in ("added_in", "removed_in")} for p in entry["params"] if not p.get("removed_in")]
    return kb


def _ratio(a: int, b: int) -> float | None:
    return round(a / b, 4) if b else None


def _prf(tp: int, fp: int, fn: int) -> dict:
    p, r = _ratio(tp, tp + fp), _ratio(tp, tp + fn)
    f1 = round(2 * p * r / (p + r), 4) if p and r else (0.0 if p is not None and r is not None else None)
    return {"tp": tp, "fp": fp, "fn": fn, "precision": p, "recall": r, "f1": f1}


def score(kb: dict, cases: list[dict], oracle: dict, seeds=None) -> dict:
    versions = oracle["pythons"]
    targets = [v for v in versions if v in apikb.target_pythons(None, kb)] or versions
    tally: dict[str, dict[str, list[int]]] = {}

    def bump(scope: str, metric: str, kind: str) -> None:
        tally.setdefault(scope, {}).setdefault(metric, [0, 0, 0])[{"tp": 0, "fp": 1, "fn": 2}[kind]] += 1

    labels_count: dict[str, int] = {}
    kb_names = {e["qualname"] for e in kb["entries"]}
    misses: list[str] = []
    for case in cases:
        result = apikb.verify_file("mod.py", case["code"], pythons=targets, kb=kb)
        for v in targets:
            truth = oracle["labels"][case["id"]][v]
            labels_count[truth] = labels_count.get(truth, 0) + 1
            if truth == "other":
                continue
            viol = any(r["line"] == case["line"] and v in r["pythons"] for r in result["violations"])
            warn = any(r["line"] == case["line"] and v in r["pythons"] for r in result["warnings"])
            in_kb = "api in kb" if case["api"] in kb_names else "api not in kb"
            for scope in ("all", f"python {v}", f"op {case['op']}", f"group {case['group']}", in_kb):
                if truth == "error":
                    bump(scope, "errors", "tp" if viol else "fn")
                    if scope == "api in kb" and not viol:
                        misses.append(f"{case['id']}@{v}")
                elif viol:
                    bump(scope, "errors", "fp")
                if truth == "warning":
                    bump(scope, "warnings", "tp" if (warn or viol) else "fn")
                elif warn and truth == "clean":
                    bump(scope, "warnings", "fp")
    seeds_fp = {"violations": 0, "warnings": 0, "details": []}
    for seed_id, raw in (seeds or SEEDS).items():
        result = apikb.verify_file("mod.py", raw.lstrip("\n"), pythons=targets, kb=kb)
        seeds_fp["violations"] += len(result["violations"])
        seeds_fp["warnings"] += len(result["warnings"])
        seeds_fp["details"] += [f"{seed_id}:{r['line']} {r['message']}" for r in result["violations"] + result["warnings"]]
    return {"targets": targets, "labels": labels_count, "missed_in_kb": misses,
            "metrics": {scope: {m: _prf(*vals) for m, vals in sorted(metrics.items())} for scope, metrics in sorted(tally.items())},
            "clean_seeds": seeds_fp}


def coverage(kb: dict, files: dict[str, str]) -> dict:
    checked, misses = 0, {}
    for path, code in files.items():
        try:
            result = apikb.verify_file(path, code, kb=kb)
        except SyntaxError:
            continue
        checked += result["checked_calls"]
        for m in result["kb_misses"]:
            misses[m["qualname"]] = misses.get(m["qualname"], 0) + 1
    total = checked + sum(misses.values())
    return {"stdlib_calls": total, "in_kb": checked, "ratio": _ratio(checked, total),
            "top_misses": sorted(misses.items(), key=lambda kv: (-kv[1], kv[0]))[:15]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="S06 API verifier benchmark")
    parser.add_argument("--python", action="append", default=[], metavar="VER=EXE")
    parser.add_argument("--seed-set", choices=sorted(SEED_SETS), default="dev")
    parser.add_argument("--oracle-cache", default=None, help="default: Experiments/s06_api_oracle[_heldout].json")
    parser.add_argument("--out", default=None, help="default: Experiments/s06_api_benchmark[_heldout].json")
    parser.add_argument("--rebuild-oracle", action="store_true")
    args = parser.parse_args(argv)
    seeds = SEED_SETS[args.seed_set]
    suffix = "" if args.seed_set == "dev" else f"_{args.seed_set}"
    args.oracle_cache = args.oracle_cache or str(REPORTS / f"s06_api_oracle{suffix}.json")
    args.out = args.out or str(REPORTS / f"s06_api_benchmark{suffix}.json")
    cases = mutants(seeds)
    cache = Path(args.oracle_cache)
    if cache.exists() and not args.rebuild_oracle:
        oracle = json.loads(cache.read_text(encoding="utf-8"))
        missing = [c["id"] for c in cases if c["id"] not in oracle["labels"]]
        if missing:
            raise SystemExit(f"oracle cache is stale ({len(missing)} new cases); rerun with --rebuild-oracle and --python")
    else:
        pythons = dict(item.split("=", 1) for item in args.python) or {"%d.%d" % sys.version_info[:2]: sys.executable}
        oracle = build_oracle(pythons, cases, seeds)
        cache.parent.mkdir(exist_ok=True)
        cache.write_text(json.dumps(oracle, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    full = apikb.load_kb()
    configs = {"baseline_kb_v1": json.loads(BASELINE_KB.read_text(encoding="utf-8")),
               "kb_v2_no_version_facts": strip_versions(full), "kb_v2_full": full}
    repo_code = {str(p.relative_to(HERE.parent)): p.read_text(encoding="utf-8")
                 for p in sorted(HERE.parent.rglob("*.py")) if "tests" not in p.parts and ".venv" not in p.parts}
    seeds_code = {k: v.lstrip("\n") for k, v in seeds.items()}
    report = {"seed_set": args.seed_set, "cases": len(cases), "seeds": len(seeds), "oracle_pythons": oracle["pythons"],
              "operators": sorted({c["op"] for c in cases}),
              "results": {name: {**score(kb, cases, oracle, seeds), "coverage": {"seeds": coverage(kb, seeds_code), "codetrust_source": coverage(kb, repo_code)}}
                          for name, kb in configs.items()}}
    Path(args.out).write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for name, res in report["results"].items():
        m = res["metrics"]["all"]
        print(f"{name:24s} errors P={m['errors']['precision']} R={m['errors']['recall']} F1={m['errors']['f1']} | "
              f"warnings P={m.get('warnings', {}).get('precision')} R={m.get('warnings', {}).get('recall')} | "
              f"seed FP v={res['clean_seeds']['violations']} w={res['clean_seeds']['warnings']} | "
              f"coverage seeds={res['coverage']['seeds']['ratio']} code={res['coverage']['codetrust_source']['ratio']}")
    print("labels:", report["results"]["kb_v2_full"]["labels"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
