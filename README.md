# 영화·드라마·예능·자연다큐 트렌드 키워드

> 키워드 데이터 출처: [Google 트렌드](https://trends.google.com/trends/?geo=KR) (Google Trends). 이 저장소의 키워드는 Google 트렌드 정보를 사용했습니다.

구글 트렌드(한국)에서 영화·드라마·예능·자연다큐 관련 검색어를 모아 날짜별로 쌓고, 분야마다 유튜브 영상 주제 아이디어 3개를 붙인다.

- 결과 보기: [keywords.html](./keywords.html) · 데이터: [keywords.csv](./keywords.csv)
- 수집 범위: 분야별 관련 검색어(최근 7일, 인기·상승) + 일간 급상승 검색어 중 연예 관련 항목
- 자연다큐: '자연 다큐'는 검색량이 적어 결과가 없어서 '다큐'·'야생 동물' 두 시드 검색어로 모음. '다큐' 쪽에는 자연과 무관한 다큐도 섞여 들어옴
- API 키 필요 없음 (구글 트렌드 웹 내부 주소와 공개 RSS 사용, 비공식이라 바뀔 수 있음)

## 쌓는 방법

```bash
pip install requests
python collect_trends.py          # data/YYYY-MM-DD.json 저장
python collect_trends.py 자연다큐  # 특정 분야만 다시 받아 오늘 파일에 합침
# data/YYYY-MM-DD_ideas.json 작성 (분야별 아이디어 3개, 급상승 검색어 분야 지정)
python build_report.py            # keywords.csv에 그 날짜 행을 넣고 keywords.html 다시 생성
```

같은 날짜를 다시 실행하면 그 날짜의 행만 교체된다. 날짜는 한국 시간 기준.

매일 07:30(한국 시간) Claude Code 클라우드 예약 작업이 [daily-trends 스킬](./.claude/skills/daily-trends/SKILL.md)로 수집·아이디어 작성·푸시를 한다. 규칙은 [CLAUDE.md](./CLAUDE.md).
