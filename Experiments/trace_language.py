"""Paired lexical stress test. Run with PYTHONPATH=Code."""
import server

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
