#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""360·384·390·412px 가로 넘침 확인 — 9개 탭 전부."""
import functools
import http.server
import socketserver
import threading
import time

ROOT = '/workspace/work/daejeon-daedeok'
PORT = 8833

handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), handler)
threading.Thread(target=httpd.serve_forever, daemon=True).start()
time.sleep(0.4)

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage'])
    for w in (360, 384, 390, 412):
        ctx = b.new_context(viewport={'width': w, 'height': 820}, is_mobile=True, has_touch=True)
        pg = ctx.new_page()
        pg.goto(f'http://127.0.0.1:{PORT}/', wait_until='load', timeout=120000)
        pg.wait_for_timeout(2500)
        tabs = pg.locator('#tabs [role=tab]')
        rows = []
        for i in range(tabs.count()):
            label = tabs.nth(i).inner_text().strip().split('\n')[0]
            tabs.nth(i).click()
            pg.wait_for_timeout(450)
            sw = pg.evaluate('document.documentElement.scrollWidth')
            iw = pg.evaluate('window.innerWidth')
            rows.append((label, sw, iw, sw - iw))
        print(w, rows)
        ctx.close()
    b.close()
