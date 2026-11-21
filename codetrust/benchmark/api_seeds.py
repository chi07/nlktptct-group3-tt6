"""Correct seed programs for the S06 API-verifier benchmark.

Each seed is a small task-style module in the spirit of BigCodeBench: a few functions using the standard
library plus ``run()``, which exercises them on fixed data inside a scratch directory. Every seed must run
on Python 3.10-3.13 with no exception, DeprecationWarning or ResourceWarning; ``api_run.py`` checks this
before mutating them. Seeds deliberately also use modules the KB does not cover (textwrap, heapq, bisect,
string, decimal, ...), so recall reflects KB coverage instead of only the APIs the rules were written for.
"""

SEEDS = {
    "s01_word_counts": '''
import collections
import re


def top_words(text, n):
    words = re.findall(r"[a-z']+", text.lower())
    return collections.Counter(words).most_common(n)


def run():
    assert top_words("the cat and the hat and the bat", 2) == [("the", 3), ("and", 2)]
''',
    "s02_csv_report": '''
import csv
import os
import statistics


def write_scores(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["name", "score"])
        writer.writerows(rows)


def mean_score(path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        scores = [float(row["score"]) for row in reader]
    return statistics.mean(scores)


def run():
    os.makedirs("out", exist_ok=True)
    path = os.path.join("out", "scores.csv")
    write_scores(path, [("a", 3), ("b", 5)])
    assert mean_score(path) == 4
''',
    "s03_json_config": '''
import json
import os


def save_config(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, sort_keys=True)


def load_config(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def merge(text, extra):
    data = json.loads(text)
    data.update(extra)
    return json.dumps(data, sort_keys=True)


def run():
    save_config("cfg.json", {"b": 1})
    assert load_config("cfg.json", {}) == {"b": 1}
    assert load_config("missing.json", {"x": 0}) == {"x": 0}
    assert merge('{"a": 1}', {"c": 2}) == '{"a": 1, "c": 2}'
''',
    "s04_file_organizer": '''
import glob
import os
import shutil


def organize(src, dst):
    os.makedirs(dst, exist_ok=True)
    moved = []
    for path in sorted(glob.glob(os.path.join(src, "*.txt"))):
        name = os.path.basename(path)
        root, ext = os.path.splitext(name)
        target = os.path.join(dst, root.upper() + ext)
        shutil.copy2(path, target)
        moved.append(target)
    return moved


def run():
    os.makedirs("in", exist_ok=True)
    for name in ("a.txt", "b.txt", "c.log"):
        with open(os.path.join("in", name), "w", encoding="utf-8") as fh:
            fh.write(name)
    assert len(organize("in", "sorted")) == 2
    shutil.rmtree("sorted", ignore_errors=True)
    assert not os.path.isdir("sorted")
''',
    "s05_dates": '''
import datetime


def age_in_days(birth, today):
    start = datetime.datetime.strptime(birth, "%Y-%m-%d")
    end = datetime.datetime.strptime(today, "%Y-%m-%d")
    return (end - start).days


def utc_stamp():
    now = datetime.datetime.now(datetime.timezone.utc)
    return now.isoformat()


def add_days(iso, days):
    moment = datetime.datetime.fromisoformat(iso)
    return (moment + datetime.timedelta(days=days)).date().isoformat()


def run():
    assert age_in_days("2020-01-01", "2020-01-31") == 30
    assert utc_stamp().endswith("+00:00")
    assert add_days("2024-02-28T10:00:00", 1) == "2024-02-29"
''',
    "s06_random_sampling": '''
import random


def draw(seed, population, k):
    random.seed(seed)
    picked = random.sample(population, k)
    deck = list(population)
    random.shuffle(deck)
    return picked, deck, random.randint(1, 6), random.choice(population)


def run():
    picked, deck, die, one = draw(7, ["a", "b", "c", "d"], 2)
    assert len(picked) == 2 and sorted(deck) == ["a", "b", "c", "d"]
    assert 1 <= die <= 6 and one in "abcd"
''',
    "s07_math_stats": '''
import math
import statistics


def describe(values):
    return {
        "mean": statistics.mean(values),
        "median": statistics.median(values),
        "stdev": round(statistics.stdev(values), 3),
        "rms": math.sqrt(sum(v * v for v in values) / len(values)),
        "log": round(math.log(max(values), 10), 3),
    }


def choose(n, k):
    return math.comb(n, k) * math.factorial(k)


def run():
    stats = describe([1.0, 2.0, 3.0, 4.0])
    assert stats["median"] == 2.5 and stats["log"] == 0.602
    assert choose(5, 2) == 20
    assert math.isclose(math.pow(27, 1 / 3), 3.0)
''',
    "s08_text_wrap": '''
import string
import textwrap


def format_paragraph(text, width):
    lines = textwrap.wrap(text, width=width)
    return "\\n".join(line.ljust(width) for line in lines)


def initials(name):
    return "".join(part[0] for part in string.capwords(name).split())


def run():
    assert format_paragraph("one two three four", 9).splitlines()[0] == "one two  "
    assert initials("ada lovelace") == "AL"
    assert textwrap.dedent("  x\\n  y") == "x\\ny"
''',
    "s09_heap_bisect": '''
import bisect
import heapq


def k_smallest(values, k):
    return heapq.nsmallest(k, values)


def merge_sorted(a, b):
    return list(heapq.merge(a, b))


def rank(sorted_values, x):
    return bisect.bisect_left(sorted_values, x)


def run():
    assert k_smallest([5, 1, 4, 2], 2) == [1, 2]
    assert merge_sorted([1, 4], [2, 3]) == [1, 2, 3, 4]
    assert rank([1, 3, 5], 4) == 2
''',
    "s10_itertools": '''
import functools
import itertools
import operator


def pairs(items):
    return list(itertools.combinations(items, 2))


def running_total(items):
    return list(itertools.accumulate(items, operator.add))


def flatten(groups):
    return list(itertools.chain.from_iterable(groups))


def product(items):
    return functools.reduce(operator.mul, items, 1)


def run():
    assert len(pairs("abcd")) == 6
    assert running_total([1, 2, 3]) == [1, 3, 6]
    assert flatten([[1], [2, 3]]) == [1, 2, 3]
    assert product([2, 3, 4]) == 24
    assert list(itertools.islice(itertools.count(5), 3)) == [5, 6, 7]
''',
    "s11_hashing": '''
import base64
import hashlib


def fingerprint(data):
    digest = hashlib.sha256(data.encode("utf-8")).hexdigest()
    return digest[:12]


def encode_token(user):
    raw = user.encode("utf-8")
    return base64.b64encode(raw).decode("ascii")


def decode_token(token):
    return base64.b64decode(token).decode("utf-8")


def run():
    assert len(fingerprint("hello")) == 12
    assert decode_token(encode_token("bob")) == "bob"
    assert hashlib.md5(b"x", usedforsecurity=False).hexdigest()
''',
    "s12_subprocess": '''
import shutil
import subprocess
import sys


def python_version():
    result = subprocess.run([sys.executable, "-c", "print(1 + 1)"], capture_output=True, text=True, check=True, timeout=30)
    return result.stdout.strip()


def has_tool(name):
    return shutil.which(name) is not None


def run():
    assert python_version() == "2"
    assert has_tool("definitely-not-a-real-tool-xyz") is False
''',
    "s13_tempfiles": '''
import os
import tempfile


def scratch_roundtrip(text):
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "note.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        with open(path, encoding="utf-8") as fh:
            return fh.read()


def run():
    assert scratch_roundtrip("hi") == "hi"
''',
    "s14_sqlite": '''
import sqlite3


def count_rows(rows):
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("CREATE TABLE t (name TEXT, score INTEGER)")
        conn.executemany("INSERT INTO t VALUES (?, ?)", rows)
        (total,) = conn.execute("SELECT COUNT(*) FROM t").fetchone()
        return total
    finally:
        conn.close()


def run():
    assert count_rows([("a", 1), ("b", 2)]) == 2
''',
    "s15_zip_archive": '''
import os
import zipfile


def make_archive(path, files):
    with zipfile.ZipFile(path, "w") as archive:
        for name, content in files.items():
            archive.writestr(name, content)
    return os.path.getsize(path)


def list_archive(path):
    with zipfile.ZipFile(path) as archive:
        return sorted(archive.namelist())


def run():
    assert make_archive("a.zip", {"x.txt": "1", "y.txt": "2"}) > 0
    assert list_archive("a.zip") == ["x.txt", "y.txt"]
''',
    "s16_url_parse": '''
import urllib.parse


def host_and_query(url):
    parts = urllib.parse.urlparse(url)
    query = urllib.parse.parse_qs(parts.query)
    return parts.hostname, query


def build(base, params):
    return base + "?" + urllib.parse.urlencode(params)


def run():
    host, query = host_and_query("https://example.com/a?x=1&x=2")
    assert host == "example.com" and query == {"x": ["1", "2"]}
    assert build("https://e.com", {"q": "a b"}) == "https://e.com?q=a+b"
''',
    "s17_logging": '''
import io
import logging


def configure(stream):
    logger = logging.getLogger("seed17")
    logger.handlers.clear()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    return logger


def run():
    stream = io.StringIO()
    logger = configure(stream)
    logger.warning("disk %d%%", 91)
    assert stream.getvalue() == "WARNING:disk 91%\\n"
''',
    "s18_decimal_money": '''
import decimal
import fractions


def split_bill(total, people):
    amount = decimal.Decimal(total) / people
    return amount.quantize(decimal.Decimal("0.01"), rounding=decimal.ROUND_HALF_UP)


def ratio(a, b):
    return fractions.Fraction(a, b).limit_denominator(100)


def run():
    assert str(split_bill("10.00", 3)) == "3.33"
    assert ratio(2, 4) == fractions.Fraction(1, 2)
''',
    "s19_dedupe_paths": '''
import os
import pathlib


def unique_names(names):
    seen, out = set(), []
    for name in names:
        stem, ext = os.path.splitext(name)
        candidate, i = name, 1
        while candidate in seen:
            candidate = f"{stem}_{i}{ext}"
            i += 1
        seen.add(candidate)
        out.append(candidate)
    return out


def write_all(folder, names):
    base = pathlib.Path(folder)
    base.mkdir(parents=True, exist_ok=True)
    for name in names:
        (base / name).write_text(name, encoding="utf-8")
    return sorted(os.listdir(folder))


def run():
    names = unique_names(["a.txt", "a.txt", "b.txt"])
    assert names == ["a.txt", "a_1.txt", "b.txt"]
    assert write_all("dst", names) == names
''',
    "s20_regex_cleanup": '''
import re


def normalize_phone(text):
    digits = re.sub(r"\\D", "", text, count=0)
    return digits if re.fullmatch(r"\\d{10}", digits) else None


def split_fields(line):
    return re.split(r"\\s*[,;]\\s*", line, maxsplit=2)


def find_emails(text):
    pattern = re.compile(r"[\\w.]+@[\\w.]+")
    return pattern.findall(text)


def run():
    assert normalize_phone("(555) 123-4567") == "5551234567"
    assert split_fields("a, b; c, d") == ["a", "b", "c, d"]
    assert find_emails("x a@b.c y d@e.f") == ["a@b.c", "d@e.f"]
''',
    "s21_deque_window": '''
import collections


def moving_average(values, size):
    window = collections.deque(maxlen=size)
    out = []
    for value in values:
        window.append(value)
        out.append(sum(window) / len(window))
    return out


def group_by_len(words):
    groups = collections.defaultdict(list)
    for word in words:
        groups[len(word)].append(word)
    return dict(groups)


def run():
    assert moving_average([2, 4, 6], 2) == [2.0, 3.0, 5.0]
    assert group_by_len(["a", "bb", "c"]) == {1: ["a", "c"], 2: ["bb"]}
''',
    "s22_time_budget": '''
import time


def retry(func, attempts, delay):
    for attempt in range(attempts):
        try:
            return func(attempt)
        except ValueError:
            time.sleep(delay)
    raise RuntimeError("gave up")


def stamp():
    return time.strftime("%Y", time.gmtime(0))


def run():
    calls = []
    def flaky(i):
        calls.append(i)
        if i < 1:
            raise ValueError
        return i
    assert retry(flaky, 3, 0.001) == 1
    assert stamp() == "1970"
''',
    "s23_inspect_api": '''
import collections.abc
import inspect


def arity(func):
    return len(inspect.signature(func).parameters)


def is_mapping(value):
    return isinstance(value, collections.abc.Mapping)


def run():
    assert arity(lambda a, b: a) == 2
    assert is_mapping({}) and not is_mapping([])
''',
    "s24_encoding_io": '''
import io
import os


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8", newline="\\n") as fh:
        fh.writelines(line + "\\n" for line in lines)


def read_upper(path):
    with open(path, "r", encoding="utf-8") as fh:
        return [line.strip().upper() for line in fh]


def buffer_size(text):
    stream = io.BytesIO(text.encode("utf-8"))
    return len(stream.getvalue())


def run():
    write_lines("l.txt", ["ä", "b"])
    assert read_upper("l.txt") == ["Ä", "B"]
    assert buffer_size("ä") == 2
    assert os.path.getsize("l.txt") == 5
''',
}
