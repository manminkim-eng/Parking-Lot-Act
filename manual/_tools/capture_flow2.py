# -*- coding: utf-8 -*-
"""도구 연계 2단계 매뉴얼 그림 — usage: python -X utf8 capture_flow2.py <루트(40·43·44·49 폴더)> <출력>
   가상 현장(만민 근린생활시설 신축공사 · 전북특별자치도 익산시 시험동 12-3 · 제1종 근생 1,000㎡ + 업무 1,200㎡ + 부속 주차 200㎡)으로
   49 보내기 창 → 40 계획 면적 받기 · 보내기 → 43 · 44 주차대수 받기를 한 원점(같은 localStorage)에서 차례로 찍는다."""
import sys, os, json, threading, functools, http.server
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT)); threading.Thread(target=srv.serve_forever, daemon=True).start()
U = f'http://127.0.0.1:{srv.server_address[1]}/'
PROJ, LOC = '만민 근린생활시설 신축공사', '전북특별자치도 익산시 시험동 12-3'
PLAN = dict(v=1, tool='Building-Design-Review', saved='2026-12-18T09:20:00+09:00', proj=PROJ, loc=LOC, uses=[dict(u='neigh1', a=1000), dict(u='office', a=1200)], park=200, balc=0)
FRZ = "(()=>{const T=new Date(2026,11,18,9,30).getTime(),D=Date;window.Date=class extends D{constructor(...a){a.length?super(...a):super(T)}static now(){return T}}})()"
HIDE = 'html,body{scroll-behavior:auto!important}#toast,.toast,#mm-toast,#pwa-banner,#ios-guide-modal,#pwa-install-bar,.pwa-install-banner,.mm-install{display:none!important}.mm-hdr{position:static!important}'
META = {}; ERR = []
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
        META[sid] = dict(w=c['width'], h=c['height'], marks=m)
    g = page('40'); g.evaluate("localStorage.clear()"); g.evaluate("([k,v])=>localStorage.setItem(k,v)", ['MANMIN_PLAN_V1', json.dumps(PLAN, ensure_ascii=False)])
    # 49 — 보내기 창(예제 층별 표 그대로, 저장은 하지 않음)
    g = page('49'); g.fill('#projectName', PROJ); g.fill('#siteLoc', LOC); g.click('.mm-flow-send'); g.wait_for_timeout(200); g.check('input[name="mm-flow-w"][value="1"]')
    shot(g, 'send49', [('.mm-flow-dlg .mm-flow-note', '사업명 · 위치 — 받는 쪽이 같은 현장인지 비교', -16), ('.mm-flow-dlg table tr:nth-child(2) th', '용도별 바닥면적(부속 주차장 제외)', -16), ('.mm-flow-ask', '공사 구분 — 증축 · 용도변경은 보내지 않음', 120), ('.mm-flow-ok', '「보내기」', None)])
    # 40 — 계획 면적 받기
    g = page('40'); g.click('[data-get=plan]'); g.wait_for_timeout(200); g.select_option('.mm-flow-dlg select', '0')
    shot(g, 'get40', [('.mm-flow-dlg .mm-flow-note', '49에서 보낸 현장 · 저장 시각', -16), ('.mm-flow-dlg tr:nth-child(3) th', '시 · 군 — 전북 14곳은 조례까지 자동', -16), ('.mm-flow-dlg select', '세부 용도를 골라야 체크됨', None), ('.mm-flow-dlg table + .mm-flow-msg', '넘기지 않은 값 · 확인할 것', None), ('.mm-flow-ok', '「채우기」', None)])
    g.click('.mm-flow-ok'); g.wait_for_timeout(400); g.click('.mm-flow-send'); g.wait_for_timeout(200)
    shot(g, 'send40', [('.mm-flow-dlg table tr:nth-child(2) th', '법정 주차대수(조례 적용)', -16), ('.mm-flow-dlg table tr:nth-child(3) th', '장애인전용 — 참고', -16), ('.mm-flow-ok', '「보내기」', None)])
    tot = g.evaluate("_lastResult&&[_lastResult.legal,_lastResult.total]"); g.click('.mm-flow-ok'); g.wait_for_timeout(200)
    # 43 · 44 — 주차대수 받기
    g = page('43'); g.fill('#projectName', PROJ); g.fill('#siteLoc', LOC); g.click('[data-get=park]'); g.wait_for_timeout(200)
    shot(g, 'get43', [('.mm-flow-dlg .mm-flow-note', '40에서 보낸 현장 · 저장 시각', -16), ('.mm-flow-dlg input[type=checkbox]', '예제 값 14가 있으면 체크가 꺼짐', 22), ('.mm-flow-dlg td .mm-flow-warn', '적용 조례 · 시행령 대수', None), ('.mm-flow-ok', '「채우기」', None)])
    g = page('44'); g.fill('#projectName', PROJ); g.fill('#siteLoc', '전북특별자치도 익산시 시험동'); g.fill('#lotNo', '12-3번지'); g.click('[data-get=park]'); g.wait_for_timeout(200)
    print('44 창', g.evaluate("document.querySelector('.mm-flow-dlg').innerText.slice(0,400)"), g.evaluate("[parkLegal.value,parkLegal.defaultValue]"))
    shot(g, 'get44', [('.mm-flow-dlg .mm-flow-note', '법정 대수 — 실제 설치(계획) 대수 아님', -16), ('.mm-flow-dlg input[type=checkbox]', '「주차 법정」에만 채움', 22), ('.mm-flow-ok', '「채우기」', None)])
    b.close()
json.dump(META, open(os.path.join(OUT, '_flow2.json'), 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
print(json.dumps({k: [v['w'], v['h'], len(v['marks'])] for k, v in META.items()}, ensure_ascii=False), '시행령 · 적용', tot, '오류', ERR)
