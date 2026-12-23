"""Paired stress test of local tracing with correct and misleading term hints."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Code"))
import server

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--check", action="store_true", help="Check the documented counts")
args = parser.parse_args()

pairs = [
    ("price", "giá bán"), ("balance", "số dư"), ("quantity", "số lượng"),
    ("discount", "mức giảm giá"), ("weight", "khối lượng"), ("height", "chiều cao"),
    ("width", "chiều rộng"), ("length", "chiều dài"), ("distance", "khoảng cách"),
    ("duration", "thời lượng"), ("tax", "thuế"), ("salary", "tiền lương"),
    ("deposit", "tiền cọc"), ("interest", "tiền lãi"), ("revenue", "doanh thu"),
    ("profit", "lợi nhuận"), ("cost", "chi phí"), ("capacity", "sức chứa"),
    ("speed", "tốc độ"), ("temperature", "nhiệt độ"),
]
source = "".join(f"def read_{key}(record):\n    return record.{key}\n" for key, _ in pairs)
for language, prompts in [
    ("vi", [f"Trả về {term}." for _, term in pairs]),
    ("en", [f"Return the {key}." for key, _ in pairs]),
    ("vi_with_term", [f"Trả về {term} ({key})." for key, term in pairs]),
    ("vi_with_wrong_term", [
        f"Trả về {term} ({pairs[index - 1][0]})."
        for index, (_, term) in enumerate(pairs)
    ]),
]:
    review = server.analyze({
        "prompt_source": "original", "allow_external_ai": False,
        "prompt": "\n".join(prompts), "ai_generated_files": ["values.py"],
        "files": [{"path": "values.py", "content": source}],
    }, persist=False)
    predictions = [[] for _ in pairs]
    for link in review["trace_links"]:
        predictions[link["requirement_index"]].append(link["line"])
    hits = sum(lines[:1] == [2 * i + 2] for i, lines in enumerate(predictions))
    print(language, "top1", hits, "no link", predictions.count([]), "total", len(pairs))
    expected_hits = {"vi": 1, "en": 20, "vi_with_term": 20, "vi_with_wrong_term": 0}
    if args.check and (hits != expected_hits[language] or not all(predictions)):
        raise SystemExit(f"Documented language result differs for {language}")
