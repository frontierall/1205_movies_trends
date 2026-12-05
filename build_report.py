"""data/<날짜>.json + data/<날짜>_ideas.json 을 keywords.csv 에 쌓고, keywords.html 을 다시 만든다.

같은 날짜를 다시 넣으면 그 날짜의 행만 바뀐다. HTML은 CSV 전체로 만들고, 최신 날짜가 맨 위에 온다.
사용: python build_report.py [YYYY-MM-DD]   (생략하면 오늘)
"""
import csv
import html
import json
import sys
import datetime as dt
KST = dt.timezone(dt.timedelta(hours=9))  # 서버 시간대와 상관없이 한국 날짜로 저장
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).parent
CSV_PATH = BASE / "keywords.csv"
HTML_PATH = BASE / "keywords.html"
COLS = ["날짜", "분야", "구분", "순위", "키워드", "수치", "메모"]
FIELDS = ["영화", "드라마", "예능", "자연다큐"]
KINDS = ["급상승", "상승", "인기", "영상 아이디어"]


def rows_for(date):
    raw = json.loads((BASE / "data" / f"{date}.json").read_text(encoding="utf-8"))
    ideas_path = BASE / "data" / f"{date}_ideas.json"
    ideas = json.loads(ideas_path.read_text(encoding="utf-8")) if ideas_path.exists() else {}
    rows = []
    for t in raw.get("daily_trending", []):
        field = ideas.get("daily_tags", {}).get(t["keyword"])
        if field:
            rows.append([date, field, "급상승", "", t["keyword"], t["traffic"], " / ".join(t["news"])])
    for field, lists in raw["fields"].items():
        for kind, key in (("상승", "rising"), ("인기", "top")):
            for i, k in enumerate(lists[key], 1):
                seed = k.get("seed", field)
                rows.append([date, field, kind, i, k["keyword"], k["value"], "" if seed == field else f"시드: {seed}"])
    for field, items in ideas.get("ideas", {}).items():
        for i, it in enumerate(items, 1):
            rows.append([date, field, "영상 아이디어", i, it["title"], "", it["material"]])
    return rows


def load_csv():
    if not CSV_PATH.exists():
        return []
    with CSV_PATH.open(encoding="utf-8-sig", newline="") as f:
        return [list(r.values()) for r in csv.DictReader(f)]


def write_csv(rows):
    with CSV_PATH.open("w", encoding="utf-8-sig", newline="") as f:  # BOM: 엑셀에서 한글 깨짐 방지
        w = csv.writer(f)
        w.writerow(COLS)
        w.writerows(rows)


def chips(rows, kind):
    items = [r for r in rows if r[2] == kind]
    if not items:
        return ""
    cls = {"급상승": "hot", "상승": "up", "인기": "top"}[kind]
    li = "".join(f'<li class="{cls}" title="{html.escape(r[6])}">{html.escape(r[4])}<span>{html.escape(str(r[5]))}</span></li>' for r in items)
    return f'<h4>{kind}</h4><ul class="chips">{li}</ul>'


def render(all_rows):
    by_date = defaultdict(list)
    for r in all_rows:
        by_date[r[0]].append(r)
    sections = []
    for date in sorted(by_date, reverse=True):
        cards = []
        for field in FIELDS:
            rows = [r for r in by_date[date] if r[1] == field]
            if not rows:
                continue
            ideas = "".join(
                f'<li><strong>{html.escape(r[4])}</strong><p>{html.escape(r[6])}</p></li>'
                for r in rows if r[2] == "영상 아이디어")
            cards.append(
                f'<article class="card"><h3>{field}</h3>'
                f'{chips(rows, "급상승")}{chips(rows, "상승")}{chips(rows, "인기")}'
                f'<h4>영상 주제 아이디어</h4><ol class="ideas">{ideas}</ol></article>')
        sections.append(f'<section><h2>{date}</h2><div class="grid">{"".join(cards)}</div></section>')
    return f"""<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>영화·드라마·예능·자연다큐 트렌드 키워드</title>
<style>
body{{font-family:'Pretendard','Malgun Gothic',system-ui,sans-serif;margin:0;background:#f6f7f9;color:#1d2330}}
header{{padding:28px 32px 8px}} h1{{margin:0;font-size:24px}} header p{{color:#5b6475;margin:6px 0 0;font-size:14px}}
section{{padding:8px 32px 24px}} h2{{font-size:18px;border-bottom:2px solid #1d2330;padding-bottom:6px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}}
.card{{background:#fff;border-radius:12px;padding:18px;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
h3{{margin:0 0 8px;font-size:18px}} h4{{margin:14px 0 6px;font-size:13px;color:#5b6475}}
.chips{{list-style:none;padding:0;margin:0;display:flex;flex-wrap:wrap;gap:6px}}
.chips li{{font-size:13px;padding:4px 10px;border-radius:999px;background:#eef0f4}}
.chips li span{{margin-left:6px;font-size:11px;color:#5b6475}}
.chips li.up{{background:#fff1e6}} .chips li.up span{{color:#c2410c;font-weight:600}}
.chips li.hot{{background:#fde8e8}} .chips li.hot span{{color:#b91c1c;font-weight:600}}
.ideas{{margin:0;padding-left:20px}} .ideas li{{margin-bottom:10px}}
.ideas p{{margin:4px 0 0;font-size:13px;color:#5b6475}}
footer{{padding:16px 32px 32px;font-size:13px;color:#5b6475}} a{{color:#1d4ed8}}
</style></head><body>
<header><h1>영화·드라마·예능·자연다큐 트렌드 키워드</h1>
<p>이 페이지의 키워드는 <a href="https://trends.google.com/trends/?geo=KR">Google 트렌드</a> 정보를 사용했습니다 (한국, 최근 7일 관련 검색어 · 일간 급상승 검색어). 수치는 구글 트렌드의 상대 점수이며, '+%'는 이전 기간 대비 상승률, '급등'은 5,000% 이상 상승입니다. 자연다큐는 '다큐'·'야생 동물' 두 검색어로 모았습니다(키워드에 마우스를 올리면 시드 표시, 점수는 시드별 기준).</p></header>
{"".join(sections)}
<footer>출처: <a href="https://trends.google.com/trends/?geo=KR">Google 트렌드</a> (Google Trends). 키워드는 Google 트렌드 정보를 사용했으며, 영상 주제 아이디어는 이 데이터를 참고해 따로 작성한 것입니다.</footer>
</body></html>"""


def main():
    date = sys.argv[1] if len(sys.argv) > 1 else dt.datetime.now(KST).date().isoformat()
    rows = [r for r in load_csv() if r[0] != date] + rows_for(date)
    rows.sort(key=lambda r: (r[0], FIELDS.index(r[1]) if r[1] in FIELDS else 9, KINDS.index(r[2]), int(r[3] or 0)))
    write_csv(rows)
    HTML_PATH.write_text(render(rows), encoding="utf-8")
    print(f"{date}: {sum(1 for r in rows if r[0] == date)} rows / total {len(rows)} rows")


if __name__ == "__main__":
    main()
