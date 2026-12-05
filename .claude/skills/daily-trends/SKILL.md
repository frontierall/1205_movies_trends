---
name: daily-trends
description: 오늘(한국 날짜) 구글 트렌드 영화·드라마·예능·자연다큐 키워드를 수집하고, 분야별 영상 아이디어 3개를 써서 keywords.csv·keywords.html에 쌓고 커밋·푸시한다. "오늘 키워드 쌓아줘", "트렌드 수집", "daily-trends", 매일 예약 작업에서 사용한다.
---

# daily-trends — 하루치 트렌드 키워드 쌓기

규칙(출처 표시·아이디어 기준·날짜)은 저장소 루트 `CLAUDE.md`를 따른다. 아래 순서대로 한다.

## 1. 준비

```bash
git pull --rebase -q
pip install -q requests
TODAY=$(TZ=Asia/Seoul date +%F)   # 날짜는 항상 한국 시간
```

`data/$TODAY_ideas.json`이 이미 있고 `keywords.csv`에 그 날짜 아이디어 행이 있으면, 오늘은 이미 쌓은 것이다. 아무것도 바꾸지 말고 "이미 완료"라고 보고하고 끝낸다.

## 2. 수집

```bash
python collect_trends.py
```

- 실패하면(429, 네트워크 오류) 3분 쉬고 한 번 더 한다.
- 그래도 실패하면 **아무것도 커밋하지 말고** 실패 원인(오류 메시지)을 보고하고 끝낸다. 반쪽 데이터를 쌓지 않는다.
- 어떤 분야만 결과가 0개면 `python collect_trends.py <분야>`로 그 분야만 한 번 더 받는다. 그래도 0개면 그대로 두고 보고에 적는다.

## 3. 아이디어 쓰기 — `data/$TODAY_ideas.json`

`data/$TODAY.json`을 읽고 형식은 `data/2026-12-05_ideas.json`을 그대로 따른다.

```json
{
  "daily_tags": {"<급상승 검색어>": "<분야>"},
  "ideas": {"영화": [{"title": "...", "material": "..."}, x3], "드라마": [...], "예능": [...], "자연다큐": [...]}
}
```

- `daily_tags`: `daily_trending` 중 뉴스 제목을 보고 **분명히** 영화·드라마·예능·자연다큐인 것만 분야를 붙인다. 애매하면 넣지 않는다. 없으면 `{}`.
- `ideas`: 분야마다 정확히 3개. 기준은 CLAUDE.md의 "영상 아이디어 기준".
- 어제 아이디어(`data/` 의 가장 최근 `_ideas.json`)와 제목·소재가 겹치지 않게 한다. 같은 키워드가 계속 뜨면 다른 각도(비교, 뒷이야기, 추천 목록 등)로 쓴다.

## 4. 쌓기와 확인

```bash
python build_report.py
```

- 출력의 `$TODAY: N rows`에서 N이 50 이상이고, 4개 분야 모두 `영상 아이디어` 행이 3개씩인지 확인한다:
  `grep "^$TODAY," keywords.csv | cut -d, -f2,3 | sort | uniq -c`
- 이상하면 커밋하지 말고 보고한다.

## 5. 기록 · 커밋 · 푸시

`CHANGELOG.md` 머리말 바로 아래에 항목을 추가한다 (release_note는 기능이 바뀔 때만 고친다 — CLAUDE.md 참고):

```markdown
## YYYY-MM-DD · 일일 트렌드 키워드 수집 (자동)

- **바뀐 것**: keywords 기록 +N행 (영화 a · 드라마 b · 예능 c · 자연다큐 d · 급상승 e), 영상 아이디어 12개
- **눈에 띈 것**: 분야별 상승률 1위 키워드 한두 개
- **남은 일**: 실패·0개 분야가 있으면 적고, 없으면 "없음"
- 작업량: 클라우드 예약 작업 (토큰 집계 없음)
```

```bash
git add data/ keywords.csv keywords.html CHANGELOG.md
git commit -m "data: $TODAY 트렌드 키워드 수집" -m "Co-Authored-By: Claude <noreply@anthropic.com>"
git push
```

푸시가 거절되면 `git pull --rebase` 후 다시 푸시한다. `main`에 바로 푸시한다(PR을 만들지 않는다).

## 6. 보고

푸시 결과(`a..b main -> main`), 분야별 행 수, 분야별 아이디어 제목 3개씩을 짧게 보고한다.
