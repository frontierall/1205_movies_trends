"""구글 트렌드에서 한국 영화·드라마·예능 관련 검색어를 모아 data/YYYY-MM-DD.json 으로 저장한다.

- 분야별 '관련 검색어'(최근 7일, 한국): 인기(top) / 상승(rising)
- 한국 일간 급상승 검색어 RSS (분야 판단용 참고 자료)
사용: python collect_trends.py
"""
import json
import time
import datetime as dt
import xml.etree.ElementTree as ET
from pathlib import Path

import requests

FIELDS = ["영화", "드라마", "예능"]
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
    pick = lambda i: [{"keyword": k["query"], "value": k["formattedValue"]} for k in lists[i]["rankedKeyword"]] if len(lists) > i else []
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


def main():
    today = dt.date.today().isoformat()
    s = session()
    result = {"date": today, "fields": {}, "daily_trending": daily_trending()}
    for f in FIELDS:
        result["fields"][f] = related(s, f)
        time.sleep(2)
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{today}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {path}")


if __name__ == "__main__":
    main()
