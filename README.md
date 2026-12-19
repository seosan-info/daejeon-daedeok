# 대전 대덕구 생활정보 (daejeon-daedeok)

대전광역시 대덕구의 생활 정보를 한 장에 모은 정적 사이트입니다. 2026-12-13 작업 지시에 따라
2026-12-13 **로컬 전용**으로 구축·1차 자체검증한 뒤, 2026-12-19 2MB 경량화를 거쳐 `seosan-info/daejeon-daedeok` 저장소로 배포했습니다(`https://seosan-info.github.io/daejeon-daedeok/`).

- 주소(배포 시): `https://seosan-info.github.io/daejeon-daedeok/`
- 기준 템플릿: 대전광역시 사이트 최신본(`https://seosan-info.github.io/daejeon/`, 2026-12-13) + 서구·중구 구축본의 화면 기준
- 기준점: 대덕구청(대전로1033번길 20) `36.34670513, 127.41556189` — 나들이·축제 거리 계산과 위치 기본값
- 탭 9개: 🏥 병의원·약국 / 🛒 마트·편의 / 💪 운동·체육 / 🛝 놀이터·키즈 / 🚗 나들이 /
  🎉 축제·공연 / 🎁 내주변할인 / 🚌 버스노선표 / 🔥 실시간핫딜 (맛집·전체 탭 없음)

## 데이터

| 탭 | 출처 | 건수 |
|---|---|---|
| 병의원·약국 | 건강보험심사평가원 공개자료(2026.9.) — 진료과목·진료시간 포함 | 311 (의원 218 · 약국 93) |
| 마트·편의 | 소상공인시장진흥공단 상가(상권)정보 + 카카오맵 공개 검색 | 252 (대형마트 9 · 동네마트 112 · 전통시장 12 · 편의점 119) |
| 운동·체육 | 같은 상가정보 + 카카오맵(공공체육 보강) | 164 (헬스 42 · 골프 39 · 요가 33 · 무예 27 · 공공체육 23) |
| 놀이터·키즈 | 카카오맵 공개 검색(공원·놀이터·키즈카페) | 100 (공원·놀이터 93 · 키즈카페·실내놀이터 7) |
| 아이 나들이 | 인근 21개 지역 사이트 나들이 풀 + 대전 명소, 대덕구청 출발 OSRM 도로 소요시간(×1.03) | 1,249 (1시간 389 · 1~2시간 600 · 2~3시간 260) |
| 축제·공연 | 대전광역시 행사안내(2026-12-12) — 2026-12~2027-02에 끝나는 일정만, 대덕구청 차로 2시간 이내 | 44 (축제·행사 2 · 공연 36 · 전시 6) |
| 내주변할인 | 12월 공용 할인 마스터(대전 최신본) + 카카오맵 대덕구 지점 | 25개 브랜드 99개 지점 |
| 버스노선표 | 국토교통부 TAGO(도시코드 25) 대전 시내버스 117개 노선 + 시외·고속·공항 11개 노선 + 철도 안내 | 117 |
| 실시간핫딜 | 공용 `hotdeal/deals.json` 을 그대로 읽어 렌더(할인율 강조 가로 리스트) | 12개 카드(전체 104개) |

개인 휴대전화(010-)는 싣지 않았고, 확인되지 않은 값은 "확인 필요"로 남겼습니다.
대덕구에는 도시철도 1호선 역이 없어, 버스 탭 아래에 가까운 역(신탄진역·판암역·대동역·대전역) 안내를 넣었습니다.

## 화면

- 상단 노란색 띠배너(`.dealdock`, 천안 스타일) → `hotdeal/` (설치 앱 모드에서는 `hotdeal/?app=1`)
- 동 필터(`.townrow`): 둥근 필(`border-radius:999px`)·가로 1줄 스크롤(`flex-wrap:nowrap; overflow-x:auto`),
  **건수 많은 동네 우선**(중리동 48 · 송촌동 44 · 법동 50 · 오정동 27 …), 켜진 동을 다시 누르면 전체
- 버스 거점 칩: 대덕구청 · 중리동 · 오정동 · 신탄진 · 한남대 · 대전역 (TAGO 정류장 이름으로 조회, 실시간 도착 확인)
- 상단 `🏠 대전 통합생활정보` 버튼은 현재 창에서 `https://seosan-info.github.io/daejeon/` 로 이동
- `sw.js`·`manifest.webmanifest` 로 홈 화면 추가 지원, `?notrack=1`·`navigator.webdriver` 조회수 제외
- `/guide/` 29쪽(주제 9 + 동 19 + 목차)과 `sitemap.xml`(30 URL) 포함

## 다시 만들기

```bash
python3 build/places.py          # 대덕구 마트·운동·놀이터 기본 수집분(상가정보)
python3 build/harvest_kakao.py   # 카카오맵 보강(공원·키즈카페·전통시장·공공체육)
python3 build/merge_shops.py     # 잡음 제거·중복 정리
python3 build/clinics.py         # 심평원 병의원·약국(+진료시간)
python3 build/kids.py            # 나들이 풀 병합 + OSRM (raw/kids_drive.json 캐시)
python3 build/events.py          # 축제·공연 (대덕구청 기준 차량 시간)
python3 build/deals.py           # 할인 브랜드 대덕구 지점
python3 build/make_images.py     # banner.jpg · og.jpg
python3 build/build_daedeok.py   # index.html · data-clinic.js
python3 tools/gen_guide.py       # guide/ · sitemap.xml
```

## 검증 결과 (2026-12-13)

- 인라인 JS 5블록 + `data-clinic.js` + `sw.js` esprima 문법 오류 **0**
- 정적 감사(`build/audit.py`): 중복 id 0 · 데이터 정합 문제 0
- quickjs + DOM 셰임(`build/jstest.py`): 9개 탭 렌더, 동 필터 311→48→311, 검색 "소아청소년과" 62곳, 야간진료 15곳
- Playwright(Chromium) 360·384·390·412px: 문서 `scrollWidth == innerWidth` → **가로 넘침 0px**(9개 탭 전부), 콘솔·페이지 오류 0
  (띄어쓰기 없는 긴 상호가 카드를 밀어내던 문제를 `overflow-wrap:anywhere` 로 막음 — 운동·체육 탭 384px 에서 407px 로 벌어지던 것 확인 후 수정)
- 동 필터 실측: `.townrow` nowrap·overflow-x auto·border-radius 999px, 버튼 23개, 중리동 선택 시 병의원 311→48, 다시 전체 311
- 실시간핫딜: 공용 `hotdeal/deals.json` 로드해 카드 12개(전체 104개) 표시
- 버스: 시내버스 117개 노선 + 시외·고속·공항 11개 노선 + 거점 칩 실시간 도착(대덕구청 정류장 No.53400/53410, B1·606·616·314·711 도착 확인)
- `/`·`/guide/` 9쪽·동 19쪽·`/sitemap.xml`·`/robots.txt`·`/manifest.webmanifest`·`/sw.js`·`/data-clinic.js`·이미지 모두 로컬 200
- 화면 캡처: `verify-shots/` (root·clinic·mart·fitness·park·kids·events·deal·bus·hotdeal·townrow)

## 검증

```bash
python3 build/syntax_check.py   # esprima 인라인 JS·data-clinic.js·sw.js 문법
python3 build/audit.py          # 구조·중복 id·데이터 정합·자산 참조
python3 build/jstest.py         # quickjs 로 9개 탭 렌더·동 필터·검색 실행
python3 build/check_bus.py      # 버스 거점 칩·실시간 도착·시외 노선(브라우저)
python3 build/check_widths.py   # 360·384·390·412px 가로 넘침 실측
python3 build/verify.py         # Playwright 실측 (LD_LIBRARY_PATH=/workspace/work/_libs/usr/lib/x86_64-linux-gnu 필요)
```

## 2MB 경량화 (2026-12-19)

- `index.html` 인라인 `DATA`(약 1.7~2.2MB)를 `data/*.json` 7개(`places`·`kids`·`parks`·`events`·`deals`·`bus`·`meta`)로 나눠 외부화했습니다. 메인 스크립트는 async IIFE 로 감싸 시작 시 `loadSiteData()` 로 병렬 fetch 합니다(대전 통합 허브 2026-12-14 변환과 같은 구조).
- `index.html` 2.1~2.6MB → 386~400KB. 배포 트리에서 2MB 초과 파일 0건.
- 빌드 원본 `data/*.json`(kids_raw·shops·kakao_extra 등)은 `build/datasrc/`로 옮겼고, `build/`·`raw/`·`verify-shots/`·`hira/`·`index.template.html` 은 `.gitignore` 로 추적에서 제외했습니다.
- 같은 날 06:00 정기 갱신 규칙대로 만료 할인·종료 축제를 정리하고(기준일 2026-12-19) `tools/gen_guide.py` 로 guide/·sitemap.xml 을 다시 만들었습니다. `tools/gen_guide.py` 는 `data/*.json` 을 읽도록 패치했습니다.
