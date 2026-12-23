"""
Share cards, schedule poster and link-preview image, built from index.html so
names and times live in one place. Re-run after any change to the schedule.

    pip install beautifulsoup4 pillow playwright     (uses the installed Chrome)
    python _source/make_cards.py
"""
import io
from html import escape
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / 'assets' / 'img'
NAME, DAY, LINK, KIND = ('Peace and Reconciliation', 'Saturday 26 December 2026', 'live.svmf.in/peace-conference', '11th annual conference on')
VENUE = 'Sri Vishnu Mohan Foundation, 7/15 New Giri Road, T. Nagar, Chennai'
BG = 'var(--ember-900)'
ART = "<style>.art{right:-20px;top:20px;width:360px}.sh{width:330px;right:-40px;top:220px}.j{position:absolute;left:0;top:20px;width:300px}.c .j{display:none}</style><img class='art' src='assets/img/dove.webp'><img class='j' src='assets/img/justice.webp'>"
soup = BeautifulSoup((ROOT / 'index.html').read_text(encoding='utf-8'), 'html.parser')
txt = lambda n: ' '.join(n.get_text(' ', strip=True).split()) if n else ''

CSS = """*{box-sizing:border-box;margin:0}body{font-family:Mulish;color:var(--ivory);line-height:1.2}
.c{position:relative;width:1080px;height:1080px;overflow:hidden;padding:64px 68px;display:flex;flex-direction:column;background:%s}
.art{position:absolute;z-index:0}.c>*:not(.art){position:relative;z-index:1}
.ev{font-weight:800;font-size:44px;max-width:560px}.ev small{display:block;font-size:30px;font-weight:700;color:var(--flame);margin-bottom:8px}
.dt{font-weight:800;font-size:38px;margin-top:26px;color:var(--flame-hi)}
.m{margin-top:auto;margin-bottom:auto;padding:100px 0 34px}.k{font-weight:900;font-size:36px;letter-spacing:.05em;text-transform:uppercase;color:var(--flame)}
.w{font-weight:900;font-size:86px;line-height:1.06;margin-top:16px;color:#fff;text-wrap:balance}.r{font-weight:600;font-size:34px;line-height:1.32;margin-top:20px;text-wrap:pretty}
.t{font-weight:800;font-style:italic;font-size:38px;line-height:1.25;margin-top:22px;color:var(--flame-hi);text-wrap:balance}
.i{margin-top:18px}.i small{display:block;font-weight:800;font-size:27px;color:var(--flame)}.i b{font-weight:900;font-size:46px;color:#fff}
.f{border-top:3px solid var(--flame);padding-top:22px;font-weight:700;font-size:27.5px;line-height:1.5}.f b{color:var(--flame-hi);font-weight:900}
.s{width:1200px;height:630px;position:relative;overflow:hidden;background:%s;text-align:center}
.s .in{position:absolute;left:285px;width:630px;top:0;height:630px;display:flex;flex-direction:column;align-items:center;justify-content:center}
.s img.wm{width:500px}.s .d{font-weight:900;font-size:43px;white-space:nowrap;color:#fff;margin-top:34px}.s .v{font-weight:700;font-size:26px;margin-top:10px}
.p{width:900px;height:1268px;background:#fff;color:var(--ink);display:flex;flex-direction:column}
.p h1{font-weight:800;font-size:40px;text-align:center;padding:22px 0 20px;margin-top:12px;border-block:12px solid var(--maroon);color:var(--maroon)}
.p .sub{text-align:center;font-weight:800;font-size:21px;white-space:nowrap;margin:16px 20px 4px}.p .b{flex:1;padding:6px 44px;display:flex;flex-direction:column;justify-content:space-between}
.p .row{display:grid;grid-template-columns:104px 1fr;gap:16px;font-size:18.5px;line-height:1.3}.p .row>b{font-weight:800}.p .row i{color:var(--maroon)}
.p .br{text-align:center;font-weight:800;color:var(--ornament);font-size:16.5px}.p .ft{background:var(--ember-900);color:var(--ivory);text-align:center;padding:16px;font-weight:700;font-size:19px;line-height:1.5}
""" % (BG, BG)
HEAD = '<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="assets/css/fonts.css"><link rel="stylesheet" href="assets/css/styles.css"><style>' + CSS + '</style>'

def card(btn):
    box = btn.find_parent(attrs={'data-start': True})
    if btn['data-card'] == 'inauguration':
        mid = '<p class="k">From 9:30 am</p><p class="w" style="font-size:76px">Inauguration</p>' + ''.join(
            f'<div class="i"><small>{escape(txt(e.select_one(".event__kind")))}</small><b>{escape(txt(e.select_one(".event__who")))}</b></div>'
            for e in box.select('.event')[2:])
    else:
        topic = txt(box.select_one('.event__topic'))
        mid = (f'<p class="k">{txt(box.select_one(".event__time"))} · {txt(box.select_one(".event__kind"))}</p>'
               f'<p class="w">{escape(txt(box.select_one(".event__who")))}</p><p class="r">{escape(txt(box.select_one(".event__role")))}</p>'
               + (f'<p class="t">{escape(topic)}</p>' if topic else ''))
    return (f'<div class="c">{ART}<p class="ev"><small>{KIND}</small>{NAME}</p><p class="dt">{DAY}</p><div class="m">{mid}</div>'
            f'<div class="f">{VENUE}<br>All are welcome. Watch live: <b>{LINK}</b></div></div>')

def poster():
    rows = ''
    for el in soup.select('#schedule .event, #schedule .pause'):
        if 'pause' in el['class']:
            rows += f'<p class="br">{escape(txt(el))}</p>'; continue
        k, w, r, t = (txt(el.select_one(s)) for s in ('.event__kind', '.event__who', '.event__role', '.event__topic'))
        lead = f'<i>{escape(k)}:</i> ' if k and k != 'Plenary talk' else ''
        rows += (f'<div class="row"><b>{txt(el.select_one(".event__time"))}</b><span>{lead}<b>{escape(w)}</b>'
                 + (f', {escape(r)}' if r else '') + (f'. <i>{escape(t)}</i>' if t else '') + '</span></div>')
    return (f'<div class="p"><h1>Schedule of Events</h1><p class="sub">{KIND} {NAME}, {DAY}</p><div class="b">{rows}</div>'
            f'<div class="ft">{VENUE}<br>All are welcome. Watch live: {LINK}</div></div>')

share = (f'<div class="s">{ART.replace("class=\'art\'", "class=\'art sh\'")}<div class="in"><p style="font-weight:800;font-size:27px;color:var(--flame);margin-bottom:22px;letter-spacing:.06em">11TH ANNUAL CONFERENCE ON</p><img class="wm" src="assets/img/wordmark.webp">'
         f'<p class="d">{DAY}</p><p class="v">Sri Vishnu Mohan Foundation, T. Nagar, Chennai</p></div></div>')

def save(png, path, cap):
    im = Image.open(io.BytesIO(png)).convert('RGB')
    for q in (88, 84, 80, 76, 70):
        im.save(path, 'JPEG', quality=q, optimize=True, progressive=True)
        if path.stat().st_size < cap * 1024: break
    assert path.stat().st_size < cap * 1024, path
    print(f'  {path.name}  {im.size}  {path.stat().st_size // 1024} KB')
    return im

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1200, 'height': 1300})
    tmp = ROOT / '_card_tmp.html'                    # beside index.html, so relative paths resolve
    def shoot(body, sel):
        tmp.write_text(HEAD + body, encoding='utf-8')
        pg.goto(tmp.as_uri()); pg.evaluate('document.fonts.ready')
        over = pg.evaluate("s=>{const e=document.querySelector(s);return [e.scrollHeight-e.clientHeight,e.scrollWidth-e.clientWidth]}", '.b' if sel == '.p' else sel)
        if sel != '.s': assert max(over[0], 0) == 0, f'content overflows by {over}: {body[:200]}'
        return pg.locator(sel).screenshot()
    try:
        for btn in soup.select('[data-card]'):
            save(shoot(card(btn), '.c'), IMG / 'cards' / f"{btn['data-card']}.jpg", 250)
        im = save(shoot(poster(), '.p'), IMG / 'posters' / 'schedule.jpg', 400)
        im.save(IMG / 'posters' / 'schedule.webp', 'WEBP', quality=84, method=6)
        save(shoot(share, '.s'), IMG / 'share.jpg', 290)
    finally:
        tmp.unlink(missing_ok=True); b.close()
