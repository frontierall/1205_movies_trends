"""구글 트렌드에서 한국 영화·드라마·예능·자연다큐 관련 검색어를 모아 data/YYYY-MM-DD.json 으로 저장한다.

- 분야별 '관련 검색어'(최근 7일, 한국): 인기(top) / 상승(rising)
  한 분야에 시드 검색어가 여럿이면 각각 받아 합친다(항목마다 seed 기록, 수치는 시드별 상대 점수).
- 한국 일간 급상승 검색어 RSS (분야 판단용 참고 자료)
사용: python collect_trends.py            # 모든 분야
      python collect_trends.py 자연다큐    # 지정한 분야만 다시 받아 오늘 파일에 합침
"""
import json
import time
import datetime as dt
KST = dt.timezone(dt.timedelta(hours=9))  # 서버 시간대와 상관없이 한국 날짜로 저장
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

# 분야 → 구글 트렌드에 넣을 시드 검색어.
# '자연 다큐'·'동물 다큐'는 검색량이 적어 결과가 비어 있어서(2026-12-05 확인) '다큐'와 '야생 동물'을 쓴다.
FIELDS = {
    "영화": ["영화"],
    "드라마": ["드라마"],
    "예능": ["예능"],
    "자연다큐": ["다큐", "야생 동물"],
}
GEO, TZ, TIME = "KR", "-540", "now 7-d"
BASE = Path(__file__).parent
OUT = BASE / "data"


def session():
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0"
    s.get("https://trends.google.com/trends/explore", params={"geo": GEO, "hl": "ko"}, timeout=20)
    return s


def related(s, keyword):
    req = {"comparisonItem": [{"keyword": keyword, "geo": GEO, "time": TIME}], "category": 0, "property": ""}
    for attempt in range(3):
        r = s.get("https://trends.google.com/trends/api/explore",
                  params={"hl": "ko", "tz": TZ, "req": json.dumps(req)}, timeout=20)
        if r.status_code == 200:
            break
        time.sleep(5 * (attempt + 1))
    r.raise_for_status()
    widget = next(w for w in json.loads(r.text[5:])["widgets"] if w["id"] == "RELATED_QUERIES")
    r = s.get("https://trends.google.com/trends/api/widgetdata/relatedsearches",
              params={"hl": "ko", "tz": TZ, "req": json.dumps(widget["request"]), "token": widget["token"]},
              timeout=20)
    r.raise_for_status()
    lists = json.loads(r.text[r.text.index("{"):])["default"]["rankedList"]
    pick = lambda i: [{"keyword": k["query"], "value": k["formattedValue"], "seed": keyword}
                      for k in lists[i]["rankedKeyword"]] if len(lists) > i else []
    return {"top": pick(0), "rising": pick(1)}


def daily_trending():
    r = requests.get("https://trends.google.com/trending/rss", params={"geo": GEO}, timeout=20)
    r.raise_for_status()
    ns = {"ht": "https://trends.google.com/trending/rss"}
    items = []
    for it in ET.fromstring(r.content).iter("item"):
        items.append({
            "keyword": it.findtext("title"),
            "traffic": it.findtext("ht:approx_traffic", namespaces=ns),
            "news": [n.findtext("ht:news_item_title", namespaces=ns) for n in it.findall("ht:news_item", ns)][:2],
        })
    return items


def collect_field(s, field):
    merged = {"top": [], "rising": []}
    for seed in FIELDS[field]:
        r = related(s, seed)
        for kind in merged:
            merged[kind] += r[kind]
        time.sleep(2)
    return merged


def main():
    import sys
    today = dt.datetime.now(KST).date().isoformat()
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{today}.json"
    only = sys.argv[1:]
    unknown = [f for f in only if f not in FIELDS]
    if unknown:
        sys.exit(f"모르는 분야: {unknown} (가능: {list(FIELDS)})")
    if only and path.exists():
        result = json.loads(path.read_text(encoding="utf-8"))  # 이미 받은 분야는 그대로 둔다
    else:
        result = {"date": today, "fields": {}, "daily_trending": daily_trending()}
    s = session()
    for f in only or FIELDS:
        result["fields"][f] = collect_field(s, f)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {path}")


if __name__ == "__main__":
    main()
