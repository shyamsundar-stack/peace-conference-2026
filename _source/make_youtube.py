"""
YouTube title, description, tags and thumbnail for the live stream, built from
index.html. Re-run after a schedule change, then paste the new text into YouTube.

    python _source/make_youtube.py
"""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

TITLE = 'Peace and Reconciliation: Peace is Born of Justice | 11th Annual Conference 2026 | Live from Chennai'
INTRO = 'The 11th annual conference on Peace and Reconciliation. Theme: Peace is Born of Justice.\nSaturday 26 December 2026 · Live from Sri Vishnu Mohan Foundation, T. Nagar, Chennai'
LINK = 'https://live.svmf.in/peace-conference'
DAY = 'Saturday 26 December 2026'
TAGS = 'Peace and Reconciliation, Peace is Born of Justice, peace conference, justice, peacebuilding, interfaith, Sri Vishnu Mohan Foundation, SVMF, Sri Gnana Advaitha Peetam, Vithal C Nadkarni, Ramkumar Sivaraman, Swami Shrihariprasad, Chennai'
HASH = '#Peace #Justice #Chennai'
BG = '#830000'
ART = "<img src='assets/img/dove.webp' style='position:absolute;right:-40px;bottom:-30px;width:520px'><img src='assets/img/justice.webp' style='position:absolute;right:90px;top:30px;width:250px;opacity:.75'>"

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / '_source' / 'youtube'; OUT.mkdir(exist_ok=True)
soup = BeautifulSoup((ROOT / 'index.html').read_text(encoding='utf-8'), 'html.parser')
txt = lambda n: ' '.join(n.get_text(' ', strip=True).split()) if n else ''

rows = []
for el in soup.select('#schedule .event, #schedule .pause'):
    if 'pause' in el['class']: rows.append(txt(el)); continue
    k, w, r, t = (txt(el.select_one(s)) for s in ('.event__kind', '.event__who', '.event__role', '.event__topic'))
    lead = k + ': ' if k and k != 'Plenary talk' else ''
    rows.append(txt(el.select_one('.event__time')) + '  ' + lead + w + (', ' + t if t else '') + (chr(10) + '      ' + r if r else ''))
desc = f"""{INTRO}

Programme (all times IST; the stream opens at 9:15 am):
""" + chr(10).join(rows) + f"""

Schedule, countdown and the live player: {LINK}

Join on Zoom: https://us02web.zoom.us/j/87692135267?pwd=UmNlTGhVVkhBdHpMM05aWkNSUXRwZz09
Meeting ID 876 9213 5267, password Krishna

Venue: Sri Vishnu Mohan Foundation, 7/15 New Giri Road, T. Nagar, Chennai. All are welcome.
Queries: Smt. Saraswathy Janakiraman, +91 98415 98263
www.srisathguru.com · www.svmf.in

{HASH}"""
assert len(TITLE) <= 100 and len(desc) <= 5000 and len(TAGS) <= 500 and not set('<>') & set(TITLE + desc)
(OUT / 'title.txt').write_text(TITLE, encoding='utf-8')
(OUT / 'description.txt').write_text(desc, encoding='utf-8')
(OUT / 'tags.txt').write_text(TAGS, encoding='utf-8')

page = f"""<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="assets/css/fonts.css"><link rel="stylesheet" href="assets/css/styles.css">
<style>*{{box-sizing:border-box;margin:0}}.y{{position:relative;width:1280px;height:720px;overflow:hidden;font-family:Mulish;color:#fff;background:{BG}}}
.in{{position:absolute;left:60px;top:0;width:700px;height:720px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}}
.in img{{width:660px}}.d{{font-weight:900;font-size:50px;margin-top:44px;white-space:nowrap}}.v{{font-weight:800;font-size:34px;margin-top:12px}}</style>
<div class="y">{ART}<div class="in"><img src="assets/img/wordmark.webp"><p class="d">{DAY}</p><p class="v">9:30 am IST · Live from Chennai</p></div></div>"""
tmp = ROOT / '_yt_tmp.html'
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome'); pg = b.new_page(viewport={'width': 1280, 'height': 720})
    try:
        tmp.write_text(page, encoding='utf-8'); pg.goto(tmp.as_uri()); pg.evaluate('document.fonts.ready')
        pg.locator('.y').screenshot(path=str(OUT / 'thumbnail.jpg'), type='jpeg', quality=90)
    finally:
        tmp.unlink(missing_ok=True); b.close()
print(len(TITLE), len(desc), (OUT / 'thumbnail.jpg').stat().st_size // 1024, 'KB')
