"""Check every API knowledge-base entry against the Python interpreters it targets (S06).

The KB in apikb/python_stdlib.json holds facts transcribed from the Python docs: when an API or a
parameter was added, deprecated or removed, plus small probe snippets. This tool runs a probe inside
each interpreter (``-I -S``: no site-packages, so shims such as setuptools' distutils cannot hide a
removal), compares what it observes with those facts and:

* prints a per-entry report and writes ``Experiments/apikb_version_diff.csv`` (``--report``);
* with ``--write``, refreshes the derived fields of each entry: ``params`` (union across versions,
  each parameter tagged with the version range in which it exists), the legacy ``signature``,
  ``min_args``/``max_args``/``keywords`` fields, and ``verified``.

Usage from Code/::

    python3 apikb_versions.py --python 3.9=/path/python3.9 --python 3.10=/path/python3.10 ... --write --report

The probe half (``--probe``) must stay importable on every probed interpreter, so it uses only
syntax available in Python 3.9.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
KB_PATH = HERE / "apikb" / "python_stdlib.json"
REPORT_CSV = HERE.parent / "Experiments" / "apikb_version_diff.csv"
REPORT_JSON = HERE.parent / "Experiments" / "apikb_version_probe.json"
KINDS = {0: "pos_only", 1: "pos_or_kw", 2: "var_pos", 3: "kw_only", 4: "var_kw"}


# --------------------------------------------------------------------------- probe (runs inside target)

def _resolve(qualname):
    import importlib
    parts = qualname.split(".")
    if len(parts) == 1:
        import builtins
        if hasattr(builtins, qualname):
            return getattr(builtins, qualname)
        return importlib.import_module(qualname)
    for cut in range(len(parts), 0, -1):
        try:
            obj = importlib.import_module(".".join(parts[:cut]))
        except ImportError:
            continue
        for attr in parts[cut:]:
            obj = getattr(obj, attr)
        return obj
    raise ImportError(qualname)


def _import_warnings(module_name):
    import importlib
    import warnings
    for name in [m for m in sys.modules if m == module_name or m.startswith(module_name + ".")]:
        del sys.modules[name]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        importlib.import_module(module_name)
    return sorted({w.category.__name__ for w in caught})


def _run_probe(code):
    import warnings
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                exec(compile(code, "<probe>", "exec"), {"__name__": "__probe__"})
            cats = sorted({w.category.__name__ for w in caught if issubclass(w.category, (DeprecationWarning, PendingDeprecationWarning, FutureWarning))})
            return "warn:" + cats[0] if cats else "ok"
        except Exception as exc:  # noqa: BLE001 - the outcome is the exception type
            return type(exc).__name__
        finally:
            os.chdir(cwd)


def probe(entries):
    import inspect
    out = {"python": "%d.%d" % sys.version_info[:2], "entries": {}}
    for entry in entries:
        qualname, record = entry["qualname"], {}
        try:
            obj = _resolve(qualname)
            record["exists"] = True
        except (ImportError, AttributeError):
            obj, record["exists"] = None, False
        if record["exists"]:
            if inspect.ismodule(obj):
                record["kind"] = "module"
                try:
                    record["import_warnings"] = _import_warnings(obj.__name__)
                except Exception as exc:  # noqa: BLE001
                    record["import_warnings"] = ["error:" + type(exc).__name__]
            else:
                record["kind"] = "class" if inspect.isclass(obj) else ("function" if callable(obj) else "attribute")
                try:
                    sig = inspect.signature(obj)
                    record["signature"] = str(sig)
                    record["params"] = [{"name": p.name, "kind": KINDS[int(p.kind)],
                                         "required": p.default is inspect.Parameter.empty and int(p.kind) not in (2, 4)}
                                        for p in sig.parameters.values() if not p.name.startswith("_")]
                except (TypeError, ValueError):
                    record["params"] = None
        record["probes"] = [_run_probe(p["code"]) for p in entry.get("probes", [])]
        out["entries"][entry["id"]] = record
    return out


# --------------------------------------------------------------------------- orchestration

def vkey(version):
    return tuple(int(x) for x in str(version).split("."))


def load_kb(path=KB_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def run_probes(pythons, kb):
    """pythons: {"3.10": "/usr/bin/python3.10", ...} -> {version: probe output}."""
    results = {}
    payload = json.dumps([{"id": e["id"], "qualname": e["qualname"], "probes": e.get("probes", [])} for e in kb["entries"]])
    for version, exe in sorted(pythons.items(), key=lambda kv: vkey(kv[0])):
        proc = subprocess.run([exe, "-I", "-S", str(Path(__file__).resolve()), "--probe"], input=payload,
                              capture_output=True, text=True, timeout=300)
        if proc.returncode:
            raise RuntimeError(f"probe failed on {version}: {proc.stderr[-2000:]}")
        data = json.loads(proc.stdout)
        if data["python"] != version:
            raise RuntimeError(f"{exe} is Python {data['python']}, not {version}")
        results[version] = data["entries"]
    return results


def expected_exists(entry, version):
    if entry.get("added_in") and vkey(version) < vkey(entry["added_in"]):
        return False
    if entry.get("removed_in") and vkey(version) >= vkey(entry["removed_in"]):
        return False
    return True


def merge_params(entry, observed):
    """Union of parameters across the versions where the API exists, tagged with added_in/removed_in."""
    versions = [v for v in observed if observed[v]["exists"] and observed[v].get("params") is not None]
    if not versions:
        return None, []
    order, present = [], {}
    for v in versions:
        for p in observed[v]["params"]:
            if p["name"] not in present:
                order.append(p)
            present.setdefault(p["name"], []).append(v)
    changed = []
    merged = []
    latest = {}
    for v in versions:
        for p in observed[v]["params"]:
            latest[p["name"]] = p
    for p in order:
        name = p["name"]
        info = dict(latest[name])
        seen = present[name]
        first, last = seen[0], seen[-1]
        if first != versions[0]:
            info["added_in"] = first
        later = [v for v in versions if vkey(v) > vkey(last)]
        if later:
            info["removed_in"] = later[0]
        shapes = {(q["kind"], q["required"]) for v in seen for q in observed[v]["params"] if q["name"] == name}
        if len(shapes) > 1:
            changed.append(name)
        merged.append(info)
    return merged, changed


def params_for(params, version):
    return [p for p in params if (not p.get("added_in") or vkey(version) >= vkey(p["added_in"]))
            and (not p.get("removed_in") or vkey(version) < vkey(p["removed_in"]))]


def exact_shapes(merged, observed):
    """Per-version parameter lists when the union cannot reproduce a version exactly (renamed, reordered,
    or a parameter whose kind changed, e.g. hashlib.sha256 in 3.13). None when the union is exact."""
    live = {v: o["params"] for v, o in observed.items() if o["exists"] and o.get("params") is not None}
    def shape(ps):
        return [(p["name"], p["kind"], p["required"]) for p in ps]
    if all(shape(params_for(merged, v)) == shape(ps) for v, ps in live.items()):
        return None
    return {v: [[p["name"], p["kind"], p["required"]] for p in ps] for v, ps in sorted(live.items(), key=lambda kv: vkey(kv[0]))}


def check_entry(entry, observed):
    """Return (problems, unprobed_facts) comparing KB facts with observations."""
    problems, unprobed = [], []
    versions = sorted(observed, key=vkey)
    for v in versions:
        exp, got = expected_exists(entry, v), observed[v]["exists"]
        if exp != got:
            problems.append(f"{v}: KB expects {'present' if exp else 'absent'}, interpreter has it {'present' if got else 'absent'}")
    kind = entry.get("kind", "function")
    live = [v for v in versions if observed[v]["exists"]]
    seen_kind = observed[live[-1]].get("kind") if live else None
    compatible = {("function", "class"), ("class", "function"), ("attribute", "class"), ("attribute", "function")}
    if seen_kind and seen_kind != kind and (kind, seen_kind) not in compatible and kind != "attribute":
        problems.append(f"kind: KB says {kind}, interpreter says {seen_kind}")
    merged, _ = merge_params(entry, observed)
    if merged is not None:
        facts = [(name, since, None) for name, since in (entry.get("added_params") or {}).items()] + \
                [(name, None, since) for name, since in (entry.get("removed_params") or {}).items()]
        for name, added, removed in facts:
            for v in live:
                params = observed[v].get("params")
                if params is None:
                    continue
                expect = (added is None or vkey(v) >= vkey(added)) and (removed is None or vkey(v) < vkey(removed))
                got = any(p["name"] == name for p in params)
                if expect != got:
                    key = "added_params" if added else "removed_params"
                    problems.append(f"{v}: {key}.{name} ({added or removed}) expects the parameter {'present' if expect else 'absent'}, it is {'present' if got else 'absent'}")
    elif entry.get("added_params") or entry.get("removed_params"):
        unprobed.append("params")
    if entry.get("deprecated_in"):
        dep = vkey(entry.get("import_warning_from") or entry["deprecated_in"])
        if kind == "module":
            for v in live:
                warned = "DeprecationWarning" in observed[v].get("import_warnings", [])
                if (vkey(v) >= dep) != warned:
                    problems.append(f"{v}: import DeprecationWarning {'missing' if not warned else 'present before ' + entry['deprecated_in']}")
        elif not any(p.get("expect", "").startswith("warn:") for p in entry.get("probes", [])):
            unprobed.append("deprecated_in")
    for i, spec in enumerate(entry.get("probes", [])):
        since, until = spec.get("from"), spec.get("until")
        for v in live:
            outcome = observed[v]["probes"][i]
            should = (since is None or vkey(v) >= vkey(since)) and (until is None or vkey(v) < vkey(until))
            if (outcome == spec["expect"]) != should:
                problems.append(f"{v}: probe {i} `{spec['code']}` gave {outcome}, expected {spec['expect'] if should else 'not ' + spec['expect']}")
    if entry.get("deprecated_params") and not any(p.get("expect", "").startswith("warn:") for p in entry.get("probes", [])):
        unprobed.append("deprecated_params")
    if entry.get("signature_source") == "manual":
        unprobed.append("signature")
    return problems, unprobed


def legacy_fields(params):
    """Derive the original min_args/max_args/keywords fields from a parameter list (latest shape)."""
    live = [p for p in params if "removed_in" not in p]
    positional = [p for p in live if p["kind"] in ("pos_only", "pos_or_kw")]
    max_args = 99 if any(p["kind"] == "var_pos" for p in live) else len(positional)
    min_args = sum(1 for p in live if p["required"])
    keywords = None if any(p["kind"] == "var_kw" for p in live) else [p["name"] for p in live if p["kind"] in ("pos_or_kw", "kw_only")]
    return min_args, max_args, keywords


def apply_results(kb, results):
    rows = []
    versions = sorted(results, key=vkey)
    for entry in kb["entries"]:
        observed = {v: results[v][entry["id"]] for v in versions}
        problems, unprobed = check_entry(entry, observed)
        merged, changed = merge_params(entry, observed)
        entry.pop("shapes", None)
        if merged is not None and entry.get("signature_source") != "manual":
            entry["params"] = merged
            shapes = exact_shapes(merged, observed)
            if shapes:
                entry["shapes"] = shapes
            latest = [v for v in versions if observed[v]["exists"] and observed[v].get("signature")][-1]
            entry["signature"] = f"{entry['qualname']}{observed[latest]['signature']}"
            entry["min_args"], entry["max_args"], entry["keywords"] = legacy_fields(merged)
        entry["verified"] = {
            "status": "mismatch" if problems else "probed",
            "pythons": versions,
            "unprobed_facts": unprobed,
            **({"problems": problems} if problems else {}),
            **({"signature_changed": changed} if changed else {}),
        }
        rows.append({
            "id": entry["id"], "kind": entry.get("kind", "function"),
            **{f"py{v}": ("present" if observed[v]["exists"] else "absent") + (
                "+deprecated" if "DeprecationWarning" in observed[v].get("import_warnings", []) else "") for v in versions},
            "added_in": entry.get("added_in") or "", "deprecated_in": entry.get("deprecated_in") or "",
            "removed_in": entry.get("removed_in") or "",
            "param_changes": "; ".join(f"{p['name']}:{p.get('added_in', '')}->{p.get('removed_in', '')}" for p in (merged or []) if "added_in" in p or "removed_in" in p),
            "status": entry["verified"]["status"], "unprobed": ",".join(unprobed), "problems": " | ".join(problems),
        })
    kb["verified_with"] = {v: "CPython " + v for v in versions}
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--probe", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--python", action="append", default=[], metavar="VER=EXE")
    parser.add_argument("--kb", default=str(KB_PATH))
    parser.add_argument("--write", action="store_true", help="refresh derived fields in the KB file")
    parser.add_argument("--report", action="store_true", help="write Experiments/apikb_version_diff.csv")
    args = parser.parse_args(argv)
    if args.probe:
        json.dump(probe(json.load(sys.stdin)), sys.stdout)
        return 0
    if not args.python:
        parser.error("give at least one --python VER=EXE")
    pythons = dict(item.split("=", 1) for item in args.python)
    kb = load_kb(args.kb)
    results = run_probes(pythons, kb)
    rows = apply_results(kb, results)
    bad = [r for r in rows if r["status"] == "mismatch"]
    for r in bad:
        print(f"MISMATCH {r['id']}: {r['problems']}")
    print(f"{len(rows)} entries, {len(rows) - len(bad)} consistent with {', '.join(sorted(pythons, key=vkey))}, {len(bad)} mismatches")
    if args.write:
        Path(args.kb).write_text(json.dumps(kb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if args.report:
        REPORT_CSV.parent.mkdir(exist_ok=True)
        with REPORT_CSV.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        REPORT_JSON.write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
