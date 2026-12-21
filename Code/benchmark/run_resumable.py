"""Resumable benchmark runner for the optional chat provider and VLP add-ons.

Reuses CASES, ORACLE and the detectors of benchmark/run.py without editing it. Differences:
a provider failure is recorded as an error and excluded from the score (run.py scores it as
"found nothing"); results are saved after every case; a provider quota error stops the run and
marks the rest not_run; --resume finishes only missing or errored cases and refuses to mix
configurations (provider, model, embedding, add-ons, code hash).

  python3 -m benchmark.run_resumable --detector llm --allow-external-ai --out ../Experiments/x.json [--resume]
  --extras judge,decomposition,dedupe,trace   (default: all; 'none' = shared pipeline as is)
  --corpus s03|s03x|all   (default s03 = the original 21 cases; s03x = 42 held-out cases whose oracle
                           must match Experiments/s03x/oracle_lock.json; all = both, 63 cases)
"""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import llm_provider  # noqa: E402
import vlp  # noqa: E402
import vlp_extras  # noqa: E402
import vlp_patch  # noqa: E402
from benchmark.cases import CASES  # noqa: E402
from benchmark.cases_s03x import CASES_X  # noqa: E402
from benchmark.oracle import ORACLE  # noqa: E402
from benchmark.oracle_s03x import ORACLE_X  # noqa: E402
from benchmark.run import DETECTORS, KINDS, _empty, tally  # noqa: E402


def usable(row):
    return bool(row) and "findings" in row and "error" not in row and "status" not in row


def is_quota(exc):
    """Quota exhausted: from the add-on provider, or from upstream vlp.py's OpenAI path, which raises a
    plain VLPError whose (fixed, user-facing) message names the quota. Retrying today cannot succeed."""
    return isinstance(exc, llm_provider.VLPQuotaError) or (isinstance(exc, vlp.VLPError) and "quota" in str(exc).lower())


CORPORA = {"s03": (CASES, ORACLE), "s03x": (CASES_X, ORACLE_X), "all": (CASES + CASES_X, {**ORACLE, **ORACLE_X})}
LOCK = ROOT.parent / "Experiments" / "s03x" / "oracle_lock.json"
LOCKED = ("benchmark/cases_s03x.py", "benchmark/oracle_s03x.py", "benchmark/cases.py", "benchmark/oracle.py")


def file_sha256(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def check_lock():
    """The extension may be scored only against the oracle that was locked before the first run."""
    if not LOCK.is_file():
        sys.exit(f"Chưa khóa oracle S03x: thiếu {LOCK}. Chạy python3 Experiments/s03x/lock_oracle.py trước lượt đầu.")
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    changed = [name for name in LOCKED if lock["sha256"].get(name) != file_sha256(name)]
    if changed:
        sys.exit(f"Corpus hoặc oracle S03x đã đổi sau khi khóa: {', '.join(changed)}.")
    return {"locked_at": lock["locked_at"], "lock_sha256": hashlib.sha256(LOCK.read_bytes()).hexdigest()}


def evaluate(detector, cases=CASES, cache=None, on_progress=None, oracle=ORACLE):
    """detector(payload) -> [{'kind', 'line'}]. cache: earlier rows by case id (resume)."""
    cache = cache or {}
    rows, quota_hit = [], False
    for case in cases:
        truth = oracle[case["id"]]
        base = {"id": case["id"], "label": truth["label"], "kind": truth["kind"]}
        if usable(cache.get(case["id"])):
            rows.append(cache[case["id"]])
        elif quota_hit:
            rows.append({**base, "status": "not_run"})
        else:
            try:
                found = detector(json.loads(json.dumps(case)))
                rows.append({**base, "found": [f["kind"] for f in found], "findings": found})
            except Exception as exc:  # provider failure: record, never count as "found nothing"
                if is_quota(exc):
                    quota_hit = True
                    rows.append({**base, "status": "not_run", "error": f"{type(exc).__name__}: {exc}"})
                else:
                    rows.append({**base, "error": f"{type(exc).__name__}: {exc}"})
        if on_progress:
            on_progress(rows)
    return summarize(rows, cases, oracle)


def summarize(rows, cases=CASES, oracle=ORACLE):
    stats = {kind: _empty() for kind in KINDS}
    by_id = {case["id"]: case for case in cases}
    for row in rows:
        if "findings" not in row:
            continue
        tally(stats, by_id[row["id"]], oracle[row["id"]], row["findings"])
    for item in stats.values():
        item["precision"] = item["tp"] / (item["tp"] + item["fp"]) if item["tp"] + item["fp"] else None
        item["recall"] = item["tp"] / (item["tp"] + item["fn"]) if item["tp"] + item["fn"] else None
    done = sum(1 for r in rows if "findings" in r)
    return {"per_kind": stats, "cases": rows,
            "errors": sum(1 for r in rows if "error" in r and r.get("status") != "not_run"),
            "not_run": sum(1 for r in rows if r.get("status") == "not_run"),
            "completed": done, "total": len(cases), "complete": done == len(cases)}


def save_atomic(path, result):
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


# Everything on the scoring path: pipeline (server.analyze builds the statements), add-ons, detectors,
# corpus and labels. A change to any of these makes earlier partial results incomparable.
HASHED = ("vlp.py", "server.py", "apikb.py", "llm_provider.py", "vlp_extras.py", "vlp_patch.py",
          "benchmark/run.py", "benchmark/cases.py", "benchmark/oracle.py", "benchmark/cases_s03x.py",
          "benchmark/oracle_s03x.py")


def code_hash():
    blob = b"".join(name.encode() + b"\0" + (ROOT / name).read_bytes() for name in HASHED)
    return hashlib.sha256(blob).hexdigest()[:16]


def parse_extras(text):
    if text == "none":
        return ()
    return tuple(part.strip() for part in text.split(",") if part.strip())


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--detector", choices=sorted(DETECTORS), default="null")
    parser.add_argument("--allow-external-ai", action="store_true")
    parser.add_argument("--out")
    parser.add_argument("--extras", default=",".join(vlp_extras.ALL))
    parser.add_argument("--resume", action="store_true", help="reuse finished cases from --out, run only the rest")
    parser.add_argument("--force-resume", action="store_true", help="resume even if the configuration changed")
    parser.add_argument("--corpus", choices=sorted(CORPORA), default="s03")
    args = parser.parse_args(argv)
    features = parse_extras(args.extras)
    cases, oracle = CORPORA[args.corpus]
    lock_info = check_lock() if args.corpus != "s03" else None

    run_info = None
    if args.detector == "llm":
        provider_on = llm_provider.install()
        local = llm_provider.is_local() if provider_on else vlp.endpoint_is_local()
        if not args.allow_external_ai and not local:
            vlp_patch.restore()
            sys.exit("Detector llm gửi prompt/mã corpus tới dịch vụ ngoài; cần --allow-external-ai.")
        active = vlp_extras.install(features)
        provider = llm_provider.provider_info() if provider_on else {
            "api": "upstream_openai_responses", "base_url": vlp.base_url(), "model": vlp.configured_model()}
        run_info = {"date": time.strftime("%Y-%m-%d %H:%M:%S"), "provider": provider,
                    "extras": list(active), "code_sha256": code_hash()}
        if args.corpus != "s03":
            run_info.update(corpus=args.corpus, oracle_lock=lock_info)
    cache = {}
    if args.resume:
        if not args.out or not Path(args.out).is_file():
            sys.exit("--resume cần --out trỏ tới tệp kết quả đã có.")
        previous = json.loads(Path(args.out).read_text(encoding="utf-8"))
        old = previous.get("run", {})
        changed = [k for k in ("provider", "extras", "code_sha256", "corpus") if old.get(k) != (run_info or {}).get(k)]
        if changed and not args.force_resume:
            sys.exit(f"Không resume: cấu hình đã đổi so với lần chạy trước ({', '.join(changed)}). "
                     "Chạy lại với --out khác, hoặc --force-resume nếu chấp nhận trộn cấu hình.")
        cache = {row["id"]: row for row in previous.get("cases", [])}
        run_info = {**old, "resumed_at": old.get("resumed_at", []) + [time.strftime("%Y-%m-%d %H:%M:%S")]}

    def snapshot(rows):
        if args.out:
            partial = summarize(rows, cases, oracle)
            partial["detector"] = args.detector
            if run_info:
                partial["run"] = run_info
            save_atomic(args.out, partial)

    result = evaluate(DETECTORS[args.detector], cases=cases, cache=cache, on_progress=snapshot, oracle=oracle)
    result["detector"] = args.detector
    if run_info:
        result["run"] = run_info
    if args.out:
        save_atomic(args.out, result)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if not result["complete"]:
        print(f"\nChưa đủ: {result['completed']}/{result['total']} ca xong, {result['not_run']} chưa chạy, "
              f"{result['errors']} lỗi. Chạy lại cùng lệnh kèm --resume để tiếp tục.", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
