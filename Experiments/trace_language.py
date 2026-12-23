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
vi_prompts = [f"Trả về {term}." for _, term in pairs]
half_glossary = "\n".join(f"{term} = {key}" for key, term in pairs[:10])
wrong_glossary = "\n".join(f"{term} = {pairs[index - 1][0]}" for index, (_, term) in enumerate(pairs))
for language, prompts, glossary in [
    ("vi", vi_prompts, ""),
    ("en", [f"Return the {key}." for key, _ in pairs], ""),
    ("vi_with_term", [f"Trả về {term} ({key})." for key, term in pairs], ""),
    ("vi_with_wrong_term", [
        f"Trả về {term} ({pairs[index - 1][0]})."
        for index, (_, term) in enumerate(pairs)
    ], ""),
    ("vi_glossary_half", vi_prompts, half_glossary),
    ("vi_glossary_wrong", vi_prompts, wrong_glossary),
]:
    review = server.analyze({
        "prompt_source": "original", "allow_external_ai": False,
        "prompt": "\n".join(prompts), "glossary": glossary, "ai_generated_files": ["values.py"],
        "files": [{"path": "values.py", "content": source}],
    }, persist=False)
    predictions = [[] for _ in pairs]
    for link in review["trace_links"]:
        predictions[link["requirement_index"]].append(link["line"])
    hits = sum(lines[:1] == [2 * i + 2] for i, lines in enumerate(predictions))
    print(language, "top1", hits, "no link", predictions.count([]), "total", len(pairs))
    via_glossary = sum(bool(link["glossary_terms"]) for link in review["trace_links"] if link["line"] == 2 * link["requirement_index"] + 2)
    if glossary:
        print(" ", language, "top1 via glossary term", via_glossary)
    expected_hits = {"vi": 1, "en": 20, "vi_with_term": 20, "vi_with_wrong_term": 0, "vi_glossary_half": 10, "vi_glossary_wrong": 0}
    if args.check and (hits != expected_hits[language] or not all(predictions)):
        raise SystemExit(f"Documented language result differs for {language}")
