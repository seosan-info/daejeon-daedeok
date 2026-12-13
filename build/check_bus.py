#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""버스노선표 탭 확인 — 거점 칩·시내버스 카드·시외·고속 목록·철도 안내."""
import functools
import http.server
import socketserver
import threading
import time

ROOT = '/workspace/work/daejeon-daedeok'
PORT = 8822

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.4)

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    pg = b.new_page(viewport={'width': 384, 'height': 860})
    pg.goto(f'http://127.0.0.1:{PORT}/', wait_until='load', timeout=120000)
    pg.wait_for_timeout(2000)
    tabs = pg.locator('#tabs [role=tab]')
    for i in range(tabs.count()):
        if '버스' in tabs.nth(i).inner_text():
            tabs.nth(i).click()
            break
    pg.wait_for_timeout(2500)
    print('hub chips', pg.eval_on_selector_all('.nstop-hub', 'e=>e.map(x=>x.textContent)'))
    print('route cards', pg.evaluate("document.querySelectorAll('#list .acc, #list article').length"))
    print('철도 안내', '신탄진역' in pg.inner_text('#list'))
    pg.screenshot(path=f'{ROOT}/verify-shots/bus-384.png')
    subs = pg.locator('#subs button')
    for i in range(subs.count()):
        if '시외' in subs.nth(i).inner_text():
            subs.nth(i).click()
            break
    pg.wait_for_timeout(1200)
    print('inter', pg.evaluate("document.querySelectorAll('#list .acc, #list article').length"))
    # 거점 칩 실제 조회 — 칩을 누르면 그 정류장 상행·하행 TOP3 가 떠야 한다
    subs0 = pg.locator('#subs button')
    for i in range(subs0.count()):
        if '시내' in subs0.nth(i).inner_text():
            subs0.nth(i).click()
            break
    pg.wait_for_timeout(800)
    chips = pg.locator('.nstop-hub')
    if chips.count():
        chips.nth(0).click()
        pg.wait_for_timeout(6000)
    body = pg.inner_text('#nstopBody')[:400].replace('\n', ' | ')
    print('hub body', body)
    b.close()
