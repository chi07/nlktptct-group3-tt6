"""Held-out seeds for the S06 benchmark.

Written after the KB and the verifier were frozen (2026-11-21) and scored once; nothing in the KB or the
verifier was changed in response to these results. Keep them out of any future tuning; add new held-out
seeds instead of editing these.
"""

SEEDS = {
    "h01_log_parser": '''
import collections
import datetime
import re

LINE = re.compile(r"^(\\S+) (\\S+) (INFO|WARN|ERROR) (.*)$")


def parse(lines):
    levels = collections.Counter()
    first = None
    for line in lines:
        match = LINE.match(line)
        if not match:
            continue
        stamp = datetime.datetime.strptime(match.group(1) + " " + match.group(2), "%Y-%m-%d %H:%M:%S")
        first = first or stamp
        levels[match.group(3)] += 1
    return first, dict(levels)


def run():
    first, levels = parse(["2024-01-02 03:04:05 INFO up", "bad", "2024-01-02 03:04:06 ERROR down"])
    assert first.minute == 4 and levels == {"INFO": 1, "ERROR": 1}
''',
    "h02_dir_sizes": '''
import os


def folder_sizes(root):
    sizes = {}
    for folder, _dirs, files in os.walk(root):
        total = sum(os.path.getsize(os.path.join(folder, f)) for f in files)
        sizes[os.path.relpath(folder, root)] = total
    return dict(sorted(sizes.items()))


def run():
    os.makedirs(os.path.join("r", "sub"), exist_ok=True)
    with open(os.path.join("r", "a.bin"), "wb") as fh:
        fh.write(b"12345")
    with open(os.path.join("r", "sub", "b.bin"), "wb") as fh:
        fh.write(b"12")
    assert folder_sizes("r") == {".": 5, "sub": 2}
''',
    "h03_matrix_stats": '''
import math
import statistics


def column_stats(rows):
    columns = list(zip(*rows))
    out = []
    for index, column in enumerate(columns):
        out.append((index, round(statistics.pstdev(column), 4), math.fsum(column)))
    return out


def run():
    stats = column_stats([[1.0, 2.0], [3.0, 4.0]])
    assert stats == [(0, 1.0, 4.0), (1, 1.0, 6.0)]
''',
    "h04_password": '''
import secrets
import string


def make_password(length):
    alphabet = string.ascii_letters + string.digits
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if any(c.isdigit() for c in password) and any(c.isalpha() for c in password):
            return password


def run():
    password = make_password(12)
    assert len(password) == 12
''',
    "h05_emails": '''
import email.utils
import re


def normalize(address):
    _name, addr = email.utils.parseaddr(address)
    if not re.match(r"^[^@\\s]+@[^@\\s]+\\.[a-z]+$", addr.lower()):
        return None
    return addr.lower()


def run():
    assert normalize("Ann <Ann@Example.COM>") == "ann@example.com"
    assert normalize("nope") is None
''',
    "h06_grouping": '''
import itertools
import operator


def totals_by_region(sales):
    ordered = sorted(sales, key=operator.itemgetter("region"))
    out = {}
    for region, rows in itertools.groupby(ordered, key=operator.itemgetter("region")):
        out[region] = sum(row["amount"] for row in rows)
    return out


def run():
    sales = [{"region": "n", "amount": 2}, {"region": "s", "amount": 3}, {"region": "n", "amount": 5}]
    assert totals_by_region(sales) == {"n": 7, "s": 3}
''',
    "h07_tar_backup": '''
import os
import tarfile


def backup(folder, archive):
    with tarfile.open(archive, "w:gz") as tar:
        for name in sorted(os.listdir(folder)):
            tar.add(os.path.join(folder, name), arcname=name)
    with tarfile.open(archive, "r:gz") as tar:
        return tar.getnames()


def run():
    os.makedirs("data", exist_ok=True)
    for name in ("x.txt", "y.txt"):
        with open(os.path.join("data", name), "w", encoding="utf-8") as fh:
            fh.write(name)
    assert backup("data", "b.tgz") == ["x.txt", "y.txt"]
''',
    "h08_time_buckets": '''
import collections
import datetime


def bucket_hours(stamps):
    counts = collections.OrderedDict()
    for stamp in stamps:
        moment = datetime.datetime.fromisoformat(stamp)
        hour = moment.replace(minute=0, second=0)
        counts[hour] = counts.get(hour, 0) + 1
    return counts


def next_hour(stamp):
    return datetime.datetime.fromisoformat(stamp) + datetime.timedelta(hours=1)


def run():
    counts = bucket_hours(["2024-01-01T10:15:00", "2024-01-01T10:45:00", "2024-01-01T11:05:00"])
    assert list(counts.values()) == [2, 1]
    assert next_hour("2024-01-01T23:30:00").day == 2
''',
    "h09_json_lines": '''
import json


def write_jsonl(path, records):
    with open(path, "w", encoding="utf-8") as fh:
        for record in records:
            fh.write(json.dumps(record, ensure_ascii=False) + "\\n")


def read_jsonl(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def run():
    write_jsonl("r.jsonl", [{"a": 1}, {"b": "é"}])
    assert read_jsonl("r.jsonl") == [{"a": 1}, {"b": "é"}]
''',
    "h10_command": '''
import os
import shlex
import subprocess
import sys


def run_command(command):
    env = dict(os.environ, LC_ALL="C")
    output = subprocess.check_output(shlex.split(command), env=env, text=True, timeout=30)
    return output.strip()


def run():
    command = shlex.quote(sys.executable) + " -c 'print(6 * 7)'"
    assert run_command(command) == "42"
    assert os.environ.get("CODETRUST_UNSET_VARIABLE", "dflt") == "dflt"
''',
    "h11_checksums": '''
import hashlib
import pathlib


def checksums(folder):
    out = {}
    for path in sorted(pathlib.Path(folder).rglob("*.txt")):
        with open(path, "rb") as fh:
            out[path.name] = hashlib.sha1(fh.read()).hexdigest()[:8]
    return out


def run():
    base = pathlib.Path("c")
    base.mkdir(exist_ok=True)
    (base / "a.txt").write_text("a", encoding="utf-8")
    assert checksums("c") == {"a.txt": "86f7e437"}
''',
    "h12_calendar": '''
import calendar
import datetime


def month_end(year, month):
    _weekday, days = calendar.monthrange(year, month)
    return datetime.date(year, month, days)


def weekdays_between(start, end):
    current, count = start, 0
    while current <= end:
        if current.isoweekday() <= 5:
            count += 1
        current += datetime.timedelta(days=1)
    return count


def run():
    assert month_end(2024, 2) == datetime.date(2024, 2, 29)
    assert weekdays_between(datetime.date(2024, 1, 1), datetime.date(2024, 1, 7)) == 5
''',
}
