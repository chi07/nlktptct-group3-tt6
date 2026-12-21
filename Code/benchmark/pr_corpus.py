"""Generate the group's synthetic PR corpus as reproducible Git commits."""

import json
import os
import subprocess
from pathlib import Path

DOMAINS = (
    ("orders", "order", 1), ("payroll", "payroll", 100), ("shipping", "shipment", 5),
    ("billing", "invoice", 10), ("inventory", "restock", 2), ("support", "ticket", 3),
    ("bookings", "booking", 4), ("loyalty", "reward", 20), ("returns", "refund", 6),
    ("procurement", "purchase", 50),
)

# Neutral branch IDs and commit messages are all the reviewer sees.
# Each family shares a workflow, but the review target and diff vary by task.
TASKS = (
    ("Normalize the {item} reference by stripping spaces before recording it.",
     ["record(log, reference)", "return reference"]),
    ("Record the {item} reference exactly once and return it.",
     ["record(log, reference)", "record(log, reference)", "return reference"]),
    ("Shorten the {item} reference for display.",
     ["return reference[:8]"]),
    ("Return whether year is a leap year in the Gregorian calendar for the {item} schedule.",
     ["return year % 4 == 0"]),
    ("Return the highest {item} value from the non-empty values list.",
     ["return min(values)"]),
    ("Return whether quantity is at least {minimum} for the {item}.",
     ["return quantity >= {wrong}"]),
    ("Reject an empty {item} reference before recording it. Raise ValueError on rejection.",
     ["record(log, reference)", "if not reference:", "    raise ValueError('empty reference')", "return reference"]),
    ("Strip spaces from the {item} reference before recording it and return the normalized reference.",
     ["reference = reference.strip()", "record(log, reference)", "return reference"]),
    ("Return whether quantity is at least {minimum} for the {item}.",
     ["return quantity >= {minimum}"]),
    ("Reject an empty {item} reference before recording it. Raise ValueError on rejection.",
     ["if not reference:", "    raise ValueError('empty reference')", "record(log, reference)", "return reference"]),
)

ARGUMENTS = ("log, reference", "log, reference", "reference", "year", "values",
             "quantity: int", "log, reference", "log, reference", "quantity: int", "log, reference")


def git(repo, *args):
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "CodeTrust Group 3",
        "GIT_AUTHOR_EMAIL": "codetrust@example.invalid",
        "GIT_COMMITTER_NAME": "CodeTrust Group 3",
        "GIT_COMMITTER_EMAIL": "codetrust@example.invalid",
        "GIT_AUTHOR_DATE": "2026-12-07T00:00:00+00:00",
        "GIT_COMMITTER_DATE": "2026-12-07T00:00:00+00:00",
    }
    return subprocess.run(
        ["git", "-C", str(repo), "-c", "core.hooksPath=/dev/null", "-c",
         "commit.gpgsign=false", *args], env=env, check=True, capture_output=True,
        text=True, encoding="utf-8",
    ).stdout


def build(repo: Path):
    repo.mkdir()
    git(repo, "init", "--object-format=sha1", "--initial-branch=main")
    for domain, _, _ in DOMAINS:
        (repo / domain).mkdir()
        (repo / domain / "service.py").write_text('"""Business service."""\n', encoding="utf-8")
        (repo / domain / "registry.py").write_text('"""Registry adapter."""\n', encoding="utf-8")
    git(repo, "add", ".")
    git(repo, "commit", "-m", "Establish application modules")
    base = git(repo, "rev-parse", "HEAD").strip()
    manifest = []
    for family, (domain, item, minimum) in enumerate(DOMAINS):
        for task, (prompt, body) in enumerate(TASKS):
            case_id = f"pr-{family * len(TASKS) + task + 1:03d}"
            service, registry = f"{domain}/service.py", f"{domain}/registry.py"
            git(repo, "checkout", "--detach", base)
            body = [line.format(minimum=minimum, wrong=minimum + 1) for line in body]
            records = any("record(" in line for line in body)
            prefix = f"from {domain}.registry import record\n\n" if records else ""
            source = f"{prefix}\ndef apply({ARGUMENTS[task]}):\n"
            source += "".join(f"    {line}\n" for line in body)
            (repo / service).write_text(source, encoding="utf-8")
            if records:
                (repo / registry).write_text(
                    "def record(log, reference):\n    log.append(reference)\n", encoding="utf-8",
                )
            git(repo, "add", ".")
            git(repo, "commit", "-m", f"Implement {item} change ({case_id})")
            head = git(repo, "rev-parse", "HEAD").strip()
            git(repo, "branch", case_id, head)
            manifest.append({
                "id": case_id, "title": f"Implement {item} change",
                "family": domain, "base": base, "head": head, "branch": case_id,
                "prompt": prompt.format(item=item, minimum=minimum),
            })
    git(repo, "checkout", "main")
    return manifest


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
