"""Lượt bổ sung 16/12/2026: chạy lại Q1-Q11 trên các bản ghi do IEEE và ACM xuất bản.
Nguồn: OpenAlex, lọc primary_location.source.publisher_lineage (IEEE P4310319808, ACM P4310319798),
cùng biểu thức title_and_abstract.search và mốc 2013 như search.py. Đây là chỉ mục OpenAlex của
hai nhà xuất bản, không phải giao diện IEEE Xplore hay ACM DL.
Chạy: python3 search_venues.py (cần mạng). Kết quả: counts_venues.csv, raw/venue_Q*.json,
venue_new_candidates.csv (bản ghi chưa có trong 25 kết quả đầu của lượt trước)."""
import csv, datetime, glob, json, re, time, unicodedata, urllib.parse, urllib.request

PUBLISHERS = {"ieee": "P4310319808", "acm": "P4310319798"}


def queries():
    src = open("search.py", encoding="utf-8").read()
    block = src[src.index("Q = ["):src.index("]\nONLY")] + "]"
    scope = {}
    exec(block, scope)
    return scope["Q"]


def norm(title):
    return re.sub(r"[^\w]", "", unicodedata.normalize("NFKC", title or "").lower())


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "codetrust-litsearch/1.0 (mailto:group3@example.edu)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def main():
    seen = set()
    for path in glob.glob("raw/Q*.json"):
        d = json.load(open(path, encoding="utf-8"))
        seen |= {norm(t[1]) for t in d["arxiv_top"]} | {norm(t[1]) for t in d["openalex_top"]}
    today = datetime.date.today().isoformat()
    counts, new = [], {}
    for qid, topic, query, _ in queries():
        row, out = [today, qid, topic, query], {"query": query}
        for name, pid in PUBLISHERS.items():
            flt = f"from_publication_date:2013-01-01,primary_location.source.publisher_lineage:{pid},title_and_abstract.search:{query}"
            d = get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": flt, "per-page": 25, "sort": "cited_by_count:desc"}))
            top = [(w.get("doi") or w["id"], w["display_name"], w.get("publication_year"), w.get("cited_by_count"),
                    ((w.get("primary_location") or {}).get("source") or {}).get("display_name")) for w in d["results"]]
            out[f"{name}_total"], out[f"{name}_top"] = d["meta"]["count"], top
            row.append(d["meta"]["count"])
            for rec in top:
                key = norm(rec[1])
                if key and key not in seen and key not in new:
                    new[key] = [qid, name, *rec]
            time.sleep(1)
        json.dump(out, open(f"raw/venue_{qid}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        counts.append(row)
    with open("counts_venues.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "qid", "topic", "query", "ieee_total", "acm_total"])
        w.writerows(counts)
    with open("venue_new_candidates.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["qid", "publisher", "id", "title", "year", "cited_by", "venue"])
        w.writerows(new.values())
    retrieved = sum(len(json.load(open(p, encoding="utf-8"))[f"{n}_top"]) for p in glob.glob("raw/venue_Q*.json") for n in PUBLISHERS)
    print(open("counts_venues.csv", encoding="utf-8").read())
    print("retrieved", retrieved, "new_vs_previous_top25", len(new))


if __name__ == "__main__":
    main()
