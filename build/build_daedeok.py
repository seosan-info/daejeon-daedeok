#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""대전 대덕구 생활정보 사이트 빌드 — 대전광역시 사이트 최신본(2026-12-13) 템플릿 + 대덕구 데이터."""
import json, os, re, html, urllib.parse

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = '/workspace/downloads/daejeon-live.html'
DATA = os.path.join(BASE, 'data')
J = lambda p: json.load(open(os.path.join(DATA, p), encoding='utf-8'))

SLUG = 'daejeon-daedeok'
LABEL = '대전 대덕구'
ORIGIN = (36.34670513, 127.41556189)          # 대전광역시 대덕구청(대전로1033번길 20)
HUB = 'https://seosan-info.github.io/daejeon/'
KIDS_CAP = {'1h': 800, '2h': 600, '3h': 260}

TOWNROW_CSS = """/* ── 구·읍·면·동 필터: 가로 1줄 스크롤 · 둥근 필 (2026-12-13) ────────── */
.townrow{display:flex;flex-wrap:nowrap;align-items:center;gap:6px;margin:10px 0 2px;padding:2px 0 4px;
  overflow-x:auto;overflow-y:hidden;-webkit-overflow-scrolling:touch;scrollbar-width:none;-ms-overflow-style:none;
  scroll-snap-type:x proximity}
.townrow::-webkit-scrollbar{display:none}
.townrow button{appearance:none;-webkit-appearance:none;flex:0 0 auto;white-space:nowrap;scroll-snap-align:start;
  border:1px solid var(--line);border-radius:999px;background:#fff;color:var(--ink2);
  font:inherit;font-size:12.8px;font-weight:700;letter-spacing:-.02em;line-height:1.15;padding:7px 13px;cursor:pointer;
  box-shadow:0 1px 1px rgba(22,33,28,.03);transition:background .16s,border-color .16s,color .16s,box-shadow .16s}
@media(hover:hover){.townrow button:hover{border-color:#ccd5cd;background:#fcfcf9}}
.townrow button[aria-pressed="true"]{background:var(--green);border-color:var(--green);color:#fff;
  box-shadow:0 6px 16px rgba(31,107,82,.24)}
.townrow button:focus-visible{outline:2px solid var(--green);outline-offset:2px}
@media(max-width:420px){.townrow button{font-size:12.2px;padding:7px 11px}}
"""

SAFETY_CSS = """/* ── 긴 이름 안전장치: 띄어쓰기 없는 긴 상호도 카드 밖으로 넘치지 않게 ───────── */
#list h3,#list .card h3,#list .card-id b{overflow-wrap:anywhere;word-break:break-word}
#list .card,#list .grid{min-width:0}
"""

BANNER_CSS = """/* ══ 천안 스타일 4: 비비드 옐로우 & 블랙 볼드 — 상단 리틀리 띠배너 ══ */
.dealdock{position:sticky!important;top:0!important;left:auto!important;right:auto!important;overflow:hidden!important;
  background:linear-gradient(92deg,#fef08a 0%,#fde047 50%,#facc15 100%)!important;color:#0f172a!important;
  border-bottom:none!important;box-shadow:0 3px 14px rgba(234,179,8,.35)!important}
.dealdock .dl-in{padding:6px 12px;min-height:44px}
.dealdock .dl-in>b{color:#0f172a!important;text-shadow:none!important;display:flex;align-items:center;justify-content:center;
  gap:6px;width:100%;font-size:12.6px;font-weight:800;letter-spacing:-.03em;text-align:center}
.dealdock .dt-tx{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dealdock .db-cta{background:#0f172a!important;color:#fde047!important;box-shadow:none!important}
.dealdock:focus-visible{outline:3px solid #0f172a!important;outline-offset:-3px}
"""

SUBWAY = """
<div class="termnote"><b>대전 도시철도·철도 — 대덕구에서 가까운 역</b>
<p>대덕구 안에는 대전 도시철도 1호선 역이 없습니다. 가장 가까운 도시철도 역은 동구의 판암역·대동역·대전역이고,
경부선 신탄진역에 무궁화호가 서며 KTX는 대전역에서 이용합니다. 첫차·막차 시각은 역마다 다르니 코레일·대전교통공사 안내를 확인하세요.</p>
<div style="overflow-x:auto;margin-top:8px"><table style="border-collapse:collapse;width:100%;font-size:13px">
<thead><tr><th style="text-align:left;padding:5px 8px;border-bottom:1px solid #e3e7e1">노선</th>
<th style="text-align:left;padding:5px 8px;border-bottom:1px solid #e3e7e1">역</th>
<th style="text-align:left;padding:5px 8px;border-bottom:1px solid #e3e7e1">위치·안내</th></tr></thead>
<tbody>
<tr><td>경부선</td><td>신탄진역</td><td>대덕구 신탄진로 807 · 무궁화호 정차</td></tr>
<tr><td>1호선</td><td>판암역</td><td>동구 판암동 · 대덕구 비래동·중리동에서 가장 가까움</td></tr>
<tr><td>1호선</td><td>대동역</td><td>동구 대동 · 대덕구 오정동 방면</td></tr>
<tr><td>1호선</td><td>대전역</td><td>동구 중앙로 215 · KTX·무궁화호 환승</td></tr>
</tbody></table></div></div>
"""


def kids():
    src = J('kids_raw.json')
    out = []
    for band in ('1h', '2h', '3h'):
        rows = [k for k in src if k['band'] == band]
        local = [k for k in rows if '대전' in (k.get('region') or '')]
        rest = [k for k in rows if k not in local]
        room = max(0, KIDS_CAP[band] - len(local))
        # 남은 자리는 가까운 순서대로 앞쪽만 자르지 않고, 밴드 전체에 고르게 퍼지게 고른다
        if room and len(rest) > room:
            step = len(rest) / room
            rest = [rest[min(len(rest) - 1, int(i * step))] for i in range(room)]
        out += local + rest
    for k in out:
        k['tags'] = ' '.join([k['n'], k.get('region') or '', k.get('kind') or '',
                              k.get('age') or '', k.get('fee') or '', '나들이 아이 키즈 아이 나들이 대전 대덕구'])
    return out


def main():
    tpl = open(TPL, encoding='utf-8').read()
    clinics = J('places.json')
    shops = J('shops.json')
    kids_src = kids()
    events = J('events.json')
    # 이미 끝난 일정은 싣지 않는다(2026-12-13 기준) — 화면 필터와 건수 표기를 맞춘다
    events = [e for e in events if (e.get('b') or '2027-01-01') >= '2026-12-13']
    # 빈칸 보완 — 시간·연령은 '확인 필요', 링크가 없으면 지도 검색으로 잇는다
    for e in events:
        e['time'] = (e.get('time') or '').strip() or '시간 확인 필요'
        e['age'] = (e.get('age') or '').strip() or '관람 연령 확인 필요'
        if not (e.get('link') or '').strip():
            e['link'] = ('https://map.naver.com/p/search/'
                         + urllib.parse.quote((e.get('venue') or '') + ' ' + e['name'] + ' 대전'))
            e['status'] = (e.get('status') or '') + ' · 예매·시간은 주최 측 안내 확인'
    deals = J('deals.json')
    def _const(name):
        i = tpl.index('const ' + name + ' = ')
        j = tpl.index('\n', i)
        return tpl[i:j].strip().split(' = ', 1)[1].rstrip(';')

    # 개인 휴대전화(010-)는 싣지 않는다 — 상가·할인 지점 포함
    mob = re.compile(r'01[016789]')
    for p in shops + clinics:
        if mob.search((p.get('tel') or '').replace('-', '')):
            p['tel'] = ''
    for b in deals['brands']:
        for st in b['stores']:
            if mob.search((st.get('tel') or '').replace('-', '')):
                st['tel'] = ''

    # ── 문자열 치환 (구체 → 일반 순서)
    pairs = [
        ('대전광역시 생활정보', '대전 대덕구 생활정보'),
        ('대전 생활정보', '대전 대덕구 생활정보'),
        ('대전 버스', '대전 시내버스'),
        ('대전광역시외버스터미널', '대전복합터미널'),
        ('DAEJEON_CLINIC', 'DAEDEOK_CLINIC'),
        ('daejeon_favs', 'daejeon_daedeok_favs'),
        ('site_stats/daejeon.json', 'site_stats/daejeon-daedeok.json'),
        ('seosan-info.github.io/daejeon/', 'seosan-info.github.io/daejeon-daedeok/'),
        ('seosan-info.github.io/daejeon</i>', 'seosan-info.github.io/daejeon-daedeok</i>'),
        ('seosan-info.github.io/daejeon<', 'seosan-info.github.io/daejeon-daedeok<'),
        ('manifest.json', 'manifest.webmanifest'),
        (' · 대전 ${b.stores.length}곳', ' · 대덕구 ${b.stores.length}곳'),
    ]
    for a, b in pairs:
        tpl = tpl.replace(a, b)

    tpl = tpl.replace(
        '국토교통부 TAGO(2026-12-12)에 등록된 대전광역시 시내버스 노선 117개 정보 기준입니다. 노선별 첫차·막차는 기점 출발·종점 도착 시각이며, 실제 정류장 도착 시각은 실시간 도착 정보에서 확인하세요.',
        '국토교통부 TAGO(2026-12-12)에 등록된 대전 시내버스 노선 117개입니다. 노선별 첫차·막차는 기점 출발·종점 도착 시각이며, 실제 정류장 도착 시각은 실시간 도착 정보에서 확인하세요. 대덕구 주요 거점(신탄진·송촌·중리·오정)은 아래 정류장 칩에서 바로 볼 수 있습니다.')
    tpl = tpl.replace('const B_SRC_CITY = "국토교통부 TAGO 버스운행정보(도시코드 25) · 대전광역시";',
                      'const B_SRC_CITY = "국토교통부 TAGO 버스운행정보(도시코드 25) · 대전광역시 · 2026-12-13";')

    # 버스 거점 칩 — 대덕구 주요 정류장(TAGO 정류장 이름으로 조회). 화면 이름과 조회 이름을 나눈다
    i = tpl.index('const NS_HUBS = [')
    j = tpl.index('];', i) + 2
    tpl = tpl[:i] + '''const NS_HUBS = [
  { t:'대덕구청', ns:["대덕구청"] },
  { t:'중리동', ns:["중리동", "중리동주민센터", "중리시장"] },
  { t:'오정동', ns:["오정동", "오정동행정복지센터"] },
  { t:'신탄진', ns:["신탄진동행정복지센터", "신탄진네거리"] },
  { t:'한남대', ns:["한남대학교", "한남대북문", "한남대대덕캠퍼스"] },
  { t:'대전역', ns:["대전역", "대전역동광장"] }
];''' + tpl[j:]

    # 할인 브랜드 여러 지점 지도 검색 기준 → 대덕구
    tpl = tpl.replace("const DEAL_AREA = '대전';", "const DEAL_AREA = '대전 대덕구';")

    # 상단 허브 → 대전 통합생활정보(현재 창 이동)
    tpl = tpl.replace('href="https://seosan-info.github.io/" data-hub-back="https://seosan-info.github.io/"',
                      'href="' + HUB + '" data-hub-back="' + HUB + '"')
    tpl = tpl.replace('aria-label="통합생활정보 전체로 이동"', 'aria-label="대전 통합생활정보로 이동"')
    tpl = tpl.replace('<span class="hb-tx">통합생활정보 전체</span>', '<span class="hb-tx">대전 통합생활정보</span>')

    # 히어로
    tpl = tpl.replace('<h1><span class="mark">대전 대덕구 생활정보</span></h1>',
                      '<h1><span class="mark">대전 대덕구 생활정보</span></h1>')
    tpl = tpl.replace('alt="대전 엑스포 한빛탑과 갑천, 겨울 저녁 도심 — 대전광역시 생활정보"',
                      'alt="대청호와 계족산 자락, 겨울 숲길 — 대전 대덕구 생활정보"')

    # 푸터 제보 폼 지역값
    tpl = tpl.replace('entry.1841348271=%EB%8C%80%EC%A0%84%EA%B4%91%EC%97%AD%EC%8B%9C',
                      'entry.1841348271=%EB%8C%80%EC%A0%84%20%EB%8C%80%EB%8D%95%EA%B5%AC')
    tpl = tpl.replace('데이터 출처: 건강보험심사평가원 · 국토교통부(TAGO)',
                      '데이터 출처: 건강보험심사평가원 · 소상공인시장진흥공단 상가정보 · 카카오맵 · 국토교통부(TAGO)')

    # 위치 기본값 → 대덕구청
    tpl = re.sub(r'const NS_DEF = \{[^}]*\};[^\n]*',
                 'const NS_DEF = { lat: %.5f, lng: %.5f };   /* 대전 대덕구청(대전로1033번길 20) — 위치를 못 받을 때 */'
                 % ORIGIN, tpl, count=1)
    tpl = re.sub(r"const NS_DEF_LABEL = '[^']*';", "const NS_DEF_LABEL = '대전 대덕구청';", tpl, count=1)

    # 동 필터 — 대덕구 행정동(건수 많은 순), 가로 1줄 스크롤
    from collections import Counter
    cnt = Counter()
    for p in shops + clinics:
        t = (p.get('town') or p.get('jibun') or '').strip()
        if t:
            cnt[t] += 1
    towns = [t for t, _ in cnt.most_common()]
    buttons = '      <button type="button" data-town="all" aria-pressed="true">전체</button>\n'
    buttons += '\n'.join(f'      <button type="button" data-town="{t}" aria-pressed="false">{t}</button>' for t in towns)
    townrow = ('    <div class="townrow" id="townrow" role="group" aria-label="동 선택">\n'
               + buttons + '\n    </div>\n')
    m = re.search(r'(<div class="searchrow" id="searchrow">.*?\n    </div>\n)(    <div class="tabs")', tpl, re.S)
    if m:
        tpl = tpl[:m.end(1)] + townrow + tpl[m.end(1):]
    else:
        raise SystemExit('townrow 삽입 위치를 찾지 못했습니다')
    # 켜진 동을 다시 누르면 해제
    tpl = tpl.replace(
        "    state.town = b.dataset.town;\n    row.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));",
        "    state.town = (state.town === b.dataset.town && b.dataset.town !== 'all') ? 'all' : b.dataset.town;\n"
        "    row.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.town === state.town)));")

    # 지하철 안내 — 시내버스 목록 아래에 붙인다
    tpl = tpl.replace("const B_SRC_CITY = \"국토교통부 TAGO 버스운행정보(도시코드 25) · 대전광역시 · 2026-12-13\";",
                      "const B_SRC_CITY = \"국토교통부 TAGO 버스운행정보(도시코드 25) · 대전광역시 · 2026-12-13\";\n"
                      "const SUBWAY_NOTE = " + json.dumps(SUBWAY, ensure_ascii=False) + ";")
    tpl = tpl.replace('+ `<div class="grid">${cards}</div>`\n    + `<p class="nstop-upd" style="margin-top:14px">출처 · ${B_SRC_CITY}</p>`;',
                      '+ `<div class="grid">${cards}</div>`\n    + SUBWAY_NOTE\n    + `<p class="nstop-upd" style="margin-top:14px">출처 · ${B_SRC_CITY}</p>`;')

    # CSS — 마지막 </style> 앞
    k = tpl.rfind('</style>')
    tpl = tpl[:k] + BANNER_CSS + TOWNROW_CSS + SAFETY_CSS + tpl[k:]

    # ── 제목·설명·키워드
    n_place = len(shops) + len(clinics)
    n_mart = sum(1 for p in shops if p['g'].startswith('mart'))
    n_fit = sum(1 for p in shops if p['g'].startswith('fit'))
    n_park = sum(1 for p in shops if p['g'].startswith('park'))
    n_deal = sum(len(b['stores']) for b in deals['brands'])
    title = f"대전 대덕구 생활정보 | 병의원·약국·마트·놀이터 {n_place:,}곳 · 축제·공연 {len(events)}건"
    desc = (f"대전 대덕구 생활 정보를 한 장에. 병의원·약국 {len(clinics):,}곳, 마트·편의 {n_mart:,}, "
            f"운동·체육 {n_fit:,}, 놀이터·키즈카페 {n_park:,}곳, 대덕구청에서 차로 3시간 안 아이 나들이 {len(kids_src):,}곳, "
            f"축제·공연·전시 {len(events)}건, 12월 할인·이벤트 {len(deals['brands'])}개 브랜드({n_deal}개 지점), "
            f"대전 시내버스 117개 노선과 신탄진역 안내까지 2026년 12월 13일 기준 공개 자료와 지도 교차확인으로 정리했습니다.")
    kw = ("대전 대덕구, 대덕구 생활정보, 송촌동, 중리동, 법동, 오정동, 신탄진동, 비래동, 석봉동, 목상동, 덕암동, "
          "대덕구청, 신탄진역, 대청호, 금강로하스대청공원, 동춘당, 계족산 황톳길, "
          "대전 병원, 야간병원, 소아과, 아이랑 갈만한곳, 키즈카페, 마트 휴무일, 축제, 대전 버스, 대전 시내버스")
    tpl = re.sub(r'<title>[^<]*</title>', '<title>' + html.escape(title) + '</title>', tpl, count=1)
    tpl = re.sub(r'<meta name="description" content="[^"]*">',
                 '<meta name="description" content="' + html.escape(desc, quote=True) + '">', tpl, count=1)
    tpl = re.sub(r'<meta name="keywords" content="[^"]*">',
                 '<meta name="keywords" content="' + html.escape(kw, quote=True) + '">', tpl, count=1)
    ogt = '대전 대덕구 — 신탄진·송촌·중리 야간병원·시내버스·아이랑 갈만한곳 한눈에'
    ogd = ('대덕구 시내버스 시간표·실시간 도착, 야간·휴일 병원·약국·소아과, 금강로하스대청공원·동춘당·계족산 황톳길 등 '
           '아이랑 갈 만한 곳, 축제·공연·전시, 마트 할인까지 한 페이지에.')
    for prop in ('og:title', 'twitter:title'):
        tpl = re.sub(r'<meta property="' + prop + r'" content="[^"]*">',
                     f'<meta property="{prop}" content="{html.escape(ogt, quote=True)}">', tpl, count=1)
        tpl = re.sub(r'<meta name="' + prop + r'" content="[^"]*">',
                     f'<meta name="{prop}" content="{html.escape(ogt, quote=True)}">', tpl, count=1)
    for prop in ('og:description', 'twitter:description'):
        for attr in ('property', 'name'):
            tpl = re.sub(r'<meta ' + attr + r'="' + prop + r'" content="[^"]*">',
                         f'<meta {attr}="{prop}" content="{html.escape(ogd, quote=True)}">', tpl, count=1)
    tpl = tpl.replace('content="https://seosan-info.github.io/daejeon-daedeok/og.jpg"',
                      'content="https://seosan-info.github.io/daejeon-daedeok/og.jpg"')
    tpl = re.sub(r'<meta property="og:image:alt" content="[^"]*">',
                 '<meta property="og:image:alt" content="대청호와 계족산 자락의 겨울 숲길을 그린 수채화풍 일러스트 — 대전 대덕구 생활정보">', tpl, count=1)

    # ── 데이터 주입
    meta = {
        'n_all': n_place + len(kids_src) + len(events),
        'n_place': n_place, 'n_kid': len(kids_src), 'n_park': n_park, 'n_event': len(events),
        'n_deal': n_deal, 'months': ['2026-12', '2027-01', '2027-02'],
        'updated': '2026-12-13', 'events_updated': '2026-12-13', 'kids_updated': '2026-12-13',
    }
    # 앱은 const BUS 를 쓰고, 정적 가이드(gen_guide)용으로 DATA.bus 에 같은 내용을 넣는다
    bus = {
        'city': json.loads(_const('BUS'))['city'],
        'term_routes': json.loads(_const('TERM_ROUTES')),
        'TERM_INFO': json.loads(_const('TERM_INFO')),
        'subway': [
            {'line': '경부선', 'st': '신탄진역', 'note': '대덕구 신탄진로 807 · 무궁화호 정차'},
            {'line': '1호선', 'st': '판암역', 'note': '동구 판암동 · 대덕구 비래동·중리동에서 가장 가까움'},
            {'line': '1호선', 'st': '대동역', 'note': '동구 대동 · 대덕구 오정동 방면'},
            {'line': '1호선', 'st': '대전역', 'note': '동구 중앙로 215 · KTX·무궁화호 환승'},
        ],
    }
    # 병의원·약국은 data-clinic.js 로 분리해 싣는다(템플릿이 로드 후 concat) — 여기서 또 넣으면 2배가 된다
    data = {'places': shops, 'kids': kids_src, 'parks': [], 'events': events,
            'deals': deals, 'bus': bus, 'meta': meta}
    js = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    i = tpl.index('const DATA = ')
    j = tpl.index('\n', i)
    tpl = tpl[:i] + 'const DATA = ' + js + ';' + tpl[j:]

    open(os.path.join(BASE, 'index.html'), 'w', encoding='utf-8').write(tpl)
    open(os.path.join(BASE, 'data-clinic.js'), 'w', encoding='utf-8').write(
        '/* 대전 대덕구 병의원·약국 %d곳 — 건강보험심사평가원 공개자료(2026.9.) 기준. */\n' % len(clinics) +
        'window.DAEDEOK_CLINIC = ' + json.dumps(clinics, ensure_ascii=False, separators=(',', ':')) + ';\n')

    print('places', len(shops) + len(clinics), '(shops', len(shops), 'clinics', len(clinics), ')')
    print('kids', len(kids_src), 'events', len(events), 'deals', len(deals['brands']), 'stores', n_deal)
    print('towns', len(towns), towns[:6])
    for k2 in ('대전광역시 생활정보', 'DAEJEON', 'site_stats/daejeon.json', 'seosan-info.github.io/daejeon/', '서구', 'SEOGU',
               '__DATA__', 'undefined', 'coupangIntent', 'coupangAppHandoff'):
        print('leftover', k2, tpl.count(k2))


if __name__ == '__main__':
    main()
