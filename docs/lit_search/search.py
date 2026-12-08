"""Truy vấn arXiv và OpenAlex, lưu số đếm và 25 kết quả đầu mỗi truy vấn.
Chạy: python3 search.py  (cần mạng). Kết quả: counts.csv, raw/*.json"""
import json, time, urllib.parse, urllib.request, re, csv, os, datetime
Q = [
 ("Q1", "intent / clarification", '"requirements clarification" AND "code generation"', 'requirements clarification code generation'),
 ("Q2", "human-in-the-loop", '"human-in-the-loop" AND "code generation" AND LLM', 'human-in-the-loop LLM code generation'),
 ("Q3", "validation of LLM code", '"LLM-generated code" AND (validation OR verification)', 'validation of LLM-generated code'),
 ("Q4", "traceability", 'traceability AND requirements AND code AND "language model"', 'requirements to code traceability language model'),
 ("Q5", "code review", '"code review" AND ("large language model" OR LLM)', 'LLM code review automation'),
 ("Q6", "industrial code review", '"modern code review" AND (industrial OR industry OR "case study")', 'modern code review industrial case study'),
 ("Q7", "symbolic execution", '"symbolic execution" AND Python AND (contract OR property)', 'symbolic execution Python contracts'),
 ("Q8", "API misuse", '"API misuse" AND detection', 'API misuse detection'),
 ("Q9", "field experiment", '("AI pair programmer" OR "coding assistant") AND (experiment OR "field study")', 'AI coding assistant field experiment developers'),
]
def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "codetrust-litsearch/1.0 (mailto:group3@example.edu)"})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read().decode()
os.makedirs("raw", exist_ok=True)
rows = []
today = datetime.date.today().isoformat()
for qid, topic, aq, oq in Q:
    a = get("https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": "abs:" + aq.replace(" AND ", " AND abs:").replace("(", "(abs:").replace(" OR ", " OR abs:").replace("abs:abs:", "abs:"), "max_results": 25, "sortBy": "relevance"}))
    an = int(re.search(r"totalResults[^>]*>(\d+)", a).group(1))
    titles = [re.sub(r"\s+", " ", t) for t in re.findall(r"<entry>.*?<title>(.*?)</title>", a, re.S)]
    ids = re.findall(r"<entry>\s*<id>(.*?)</id>", a, re.S)
    time.sleep(3)
    o = json.loads(get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": "from_publication_date:2013-01-01,title_and_abstract.search:" + aq, "per-page": 25, "sort": "cited_by_count:desc"})))
    on = o["meta"]["count"]
    json.dump({"arxiv_query": aq, "arxiv_total": an, "arxiv_top": list(zip(ids, titles)),
               "openalex_query": "title_and_abstract.search:" + aq, "openalex_total": on,
               "openalex_top": [(w.get("doi") or w["id"], w["display_name"], w.get("publication_year"), w.get("cited_by_count")) for w in o["results"]]},
              open(f"raw/{qid}.json", "w"), ensure_ascii=False, indent=1)
    rows.append([today, qid, topic, aq, an, on])
    time.sleep(1)
with open("counts.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["date", "qid", "topic", "arxiv_abs_query", "arxiv_total", "openalex_total_same_query_from2013"]); w.writerows(rows)
print(open("counts.csv").read())
