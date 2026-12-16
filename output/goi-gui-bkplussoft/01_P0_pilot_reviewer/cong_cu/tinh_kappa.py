"""Tính đồng thuận giữa hai người gán nhãn. Chỉ in số đếm, không in mã PR, SHA hay đường dẫn."""
import csv, json, sys
from collections import Counter

def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return {(r["pr_id"], r["head_sha"], r["criterion_id"]): r["label"].strip() for r in csv.DictReader(f)}

a, b = load(sys.argv[1]), load(sys.argv[2])
if set(a) != set(b):
    sys.exit("Hai tệp nhãn không cùng danh sách tiêu chí.")
labels = {"met", "unmet", "pending"}
if not all(v in labels for v in [*a.values(), *b.values()]):
    sys.exit("Nhãn chỉ được là met, unmet hoặc pending.")
n = len(a)
agree = sum(a[k] == b[k] for k in a)
ca, cb = Counter(a.values()), Counter(b.values())
pe = sum(ca[l] * cb[l] for l in labels) / (n * n) if n else 0
po = agree / n if n else 0
kappa = (po - pe) / (1 - pe) if n and pe < 1 else None
print(json.dumps({"tieu_chi": n, "dong_thuan": agree, "kappa": kappa,
                  "nguoi_1": dict(ca), "nguoi_2": dict(cb)}, ensure_ascii=False, indent=1))
