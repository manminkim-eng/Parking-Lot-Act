# -*- coding: utf-8 -*-
"""MM-FLOW v1.6 매뉴얼 그림 — usage: python -X utf8 capture_flow6.py <루트(40 폴더)> <출력>
   가상 현장(만민 근린생활시설 신축공사 · 전북특별자치도 익산시 시험동 12-3): 88이 보낸 근생 1개 층 + 다세대주택(59.5㎡ × 4 · 84㎡ × 4세대)을 40 「📐 계획 면적 받기」로 연 창."""
import sys, os, json, threading, functools, http.server
from playwright.sync_api import sync_playwright
ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_address[1]}/'
PROJ, LOC = '만민 근린생활시설 신축공사', '전북특별자치도 익산시 시험동 12-3'
PLAN = dict(v=1, saved='2027-01-01T09:20:00+09:00', proj=PROJ, loc=LOC, uses=[dict(u='neigh1', a=180), dict(u='apt', a=720)], park=0, balc=0, bldg=185, gfa=900, far=900, fa=5, fb=0, h=16.5, w=1, units=[dict(u='apt', a=59.5, n=4), dict(u='apt', a=84, n=4)])
PLAN['from'] = 'Mass-Feasibility'
FRZ = "(()=>{const T=new Date(2027,0,1,9,30).getTime(),D=Date;window.Date=class extends D{constructor(...a){a.length?super(...a):super(T)}static now(){return T}}})()"
HIDE = 'html,body{scroll-behavior:auto!important}#toast,.toast,#mm-toast,#pwa-banner,#ios-guide-modal,#pwa-install-bar,.pwa-install-banner,.mm-install{display:none!important}.mm-hdr{position:static!important}'
ERR = []
with sync_playwright() as p:
    b = p.chromium.launch(); cx = b.new_context(viewport=dict(width=1440, height=900), device_scale_factor=1.25, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul'); cx.add_init_script(FRZ)
    g = cx.new_page(); g.on('pageerror', lambda e: ERR.append(str(e))); g.goto(U + '40/index.html', wait_until='networkidle'); g.evaluate("localStorage.clear()"); g.evaluate("([k,v])=>localStorage.setItem(k,v)", ['MANMIN_PLAN_V1', json.dumps(PLAN, ensure_ascii=False)]); g.reload(wait_until='networkidle'); g.add_style_tag(content=HIDE)
    g.fill('#a4ProjName', PROJ); g.click('[data-get=plan]'); g.wait_for_timeout(300); s = g.locator('.mm-flow-dlg select')
    for i in range(s.count()): s.nth(i).select_option(index=1)
    g.evaluate("document.activeElement&&document.activeElement.blur()"); g.wait_for_timeout(200); print(g.evaluate("document.querySelector('.mm-flow-dlg').innerText"))
    r = g.locator('.mm-flow-dlg').bounding_box(); c = {k: round(v) for k, v in dict(x=r['x'] - 16, y=r['y'] - 16, width=r['width'] + 32, height=r['height'] + 32).items()}; g.screenshot(path=os.path.join(OUT, 's35_flow_units.png'), clip=c); m = []
    for n, (sel, t, at) in enumerate([('.mm-flow-dlg .mm-flow-note', '88에서 보낸 현장 · 저장 시각', -16), ('.mm-flow-dlg tr:has-text("59.5")', '공동주택 줄 — 주택형별 전용면적 · 세대 수', -16), ('.mm-flow-ok', '「채우기」', None)], 1):
        q = g.locator(sel).first.bounding_box(); x = q['x'] + (q['width'] + 4 if at is None else q['width'] + at)
        m.append(dict(n=n, label=t, x=round(100 * (x - c['x']) / c['width'], 2), y=round(100 * (q['y'] - c['y']) / c['height'], 2), w=0, h=round(100 * q['height'] / c['height'], 2)))
    json.dump({'s35_flow_units': dict(w=c['width'], h=c['height'], marks=m)}, open(os.path.join(OUT, '_flow6.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1); b.close()
print('오류', ERR)
