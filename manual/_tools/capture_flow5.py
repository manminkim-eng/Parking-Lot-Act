# -*- coding: utf-8 -*-
"""MM-FLOW v1.5 매뉴얼 그림 — usage: python -X utf8 capture_flow5.py <루트(40 · 44 · 49 폴더)> <출력>
   가상 현장(만민 근린생활시설 신축공사 · 전북특별자치도 익산시 시험동 12-3): 49 층별 표에 노대 2곳(1층 근생 · 업무 겸용 층 / 2층 업무 층)을 넣고
   ① 49 「📤 계획 면적 보내기」 노대 귀속 용도 고르기 ② 40 「📐 계획 면적 받기」 노대 포함 · 같은 현장 근거 ③ 44 위치가 일부만 맞을 때 노란 안내를 찍는다."""
import sys, os, json, threading, functools, http.server
from playwright.sync_api import sync_playwright
ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_address[1]}/'
PROJ, LOC = '만민 근린생활시설 신축공사', '전북특별자치도 익산시 시험동 12-3'
FRZ = "(()=>{const T=new Date(2026,11,18,9,30).getTime(),D=Date;window.Date=class extends D{constructor(...a){a.length?super(...a):super(T)}static now(){return T}}})()"
HIDE = 'html,body{scroll-behavior:auto!important}#toast,.toast,#mm-toast,#pwa-banner,#ios-guide-modal,#pwa-install-bar,.pwa-install-banner,.mm-install{display:none!important}.mm-hdr{position:static!important}'
META = {}; ERR = []; TXT = {}
with sync_playwright() as p:
    b = p.chromium.launch(); cx = b.new_context(viewport=dict(width=1440, height=900), device_scale_factor=1.25, service_workers='block', locale='ko-KR', timezone_id='Asia/Seoul'); cx.add_init_script(FRZ)
    def page(n):
        g = cx.new_page(); g.on('pageerror', lambda e: ERR.append(f'{n}: {e}')); g.goto(U + n + '/index.html', wait_until='networkidle'); g.add_style_tag(content=HIDE); return g
    def shot(g, sid, marks):
        g.evaluate("document.activeElement&&document.activeElement.blur()"); g.wait_for_timeout(150)
        r = g.locator('.mm-flow-dlg').bounding_box(); c = {k: round(v) for k, v in dict(x=r['x'] - 16, y=r['y'] - 16, width=r['width'] + 32, height=r['height'] + 32).items()}
        f = os.path.join(OUT, sid); g.screenshot(path=f + '.png', clip=c); m = []
        for n, (sel, t, at) in enumerate(marks, 1):
            q = g.locator(sel).first.bounding_box(); x = q['x'] + (q['width'] + 4 if at is None else at if at >= 0 else q['width'] + at)
            m.append(dict(n=n, label=t, x=round(100 * (x - c['x']) / c['width'], 2), y=round(100 * (q['y'] - c['y']) / c['height'], 2), w=0, h=round(100 * q['height'] / c['height'], 2)))
        META[sid] = dict(w=c['width'], h=c['height'], marks=m); TXT[sid] = g.evaluate("document.querySelector('.mm-flow-dlg').innerText")
    g = page('49'); g.evaluate("localStorage.clear()"); g.fill('#projectName', PROJ); g.fill('#siteLoc', LOC)
    g.evaluate("""()=>{ROWS=[{fl:1,u:'neigh1',a:300,r:0},{fl:1,u:'office',a:200,r:0},{fl:1,u:'parking',a:100,r:0},{fl:2,u:'office',a:500,r:0},{fl:3,u:'office',a:500,r:0}];renderRows();LIST.balc=[{fl:1,a:12,len:4},{fl:2,a:14,len:5}];renderLists();document.getElementById('bWall').value=600;recalc();}""")
    g.click('.mm-flow-send'); g.wait_for_timeout(200); g.check('input[name="mm-flow-w"][value="1"]'); g.select_option('.mm-flow-dlg select[data-b]', 'neigh1')
    shot(g, 'send49_balc', [('.mm-flow-dlg tr >> text=노대 6.5', '용도가 하나뿐인 층의 노대 — 자동으로 정함', None), ('.mm-flow-dlg .mm-flow-msg >> nth=0', '노대가 있는 층 중 용도가 둘 이상인 층이 있음', None), ('.mm-flow-dlg select[data-b]', '1층 노대 — 귀속 용도 고르기(모르면 「모름」)', None), ('.mm-flow-ok', '「보내기」 — 안 고르면 막힘', None)])
    g.click('.mm-flow-ok'); g.wait_for_timeout(200); plan = g.evaluate("localStorage.getItem('MANMIN_PLAN_V1')")
    g = page('40'); g.fill('#a4ProjName', PROJ); g.click('[data-get=plan]'); g.wait_for_timeout(200)
    sels = g.locator('.mm-flow-dlg select')
    for i in range(sels.count()): sels.nth(i).select_option(index=1)
    shot(g, 'get40_balc', [('.mm-flow-dlg .mm-flow-note >> text=같은 현장으로 본 근거', '같은 현장으로 본 근거 — 사업명이 같음', None), ('.mm-flow-dlg td >> text=노대 6 ㎡ 포함', '노대를 49에서 정한 용도 면적에 더함', None), ('.mm-flow-ok', '「채우기」', None)])
    g = page('44'); g.fill('#siteLoc', '전북특별자치도 익산시 시험동'); g.select_option('#workType', '신축'); g.click('[data-get=plan]'); g.wait_for_timeout(200)
    shot(g, 'get44_loose', [('.mm-flow-dlg .mm-flow-msg >> nth=0', '위치가 일부만 맞음 — 체크를 모두 끔', None), ('.mm-flow-dlg input[type=checkbox]', '같은 현장이면 필요한 칸을 직접 체크', 22), ('.mm-flow-ok', '「채우기」', None)])
    b.close()
json.dump(META, open(os.path.join(OUT, '_flow5.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(json.dumps({k: [v['w'], v['h'], len(v['marks'])] for k, v in META.items()}, ensure_ascii=False), '오류', ERR); print(plan)
for k, v in TXT.items(): print('==', k); print(v[:900])
