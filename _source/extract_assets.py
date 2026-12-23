"""Lift the artwork out of the invitation PDF (nothing is redrawn).
    pip install pymupdf pillow
    python _source/extract_assets.py "path/to/Peace 2026.pdf"
Then run make_cards.py, which builds the share cards from the page."""
import io, sys
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw
IMG = Path(__file__).resolve().parent.parent / 'assets' / 'img'
doc = pymupdf.open(sys.argv[1]); page = doc[0]
def webp(im, name, q=84):
    im.save(IMG / f'{name}.webp', 'WEBP', quality=q, method=6); print(name, im.size, (IMG / f'{name}.webp').stat().st_size // 1024, 'KB')
def trim(im): return im.crop(im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
def shot(p, z, clip=None): return Image.open(io.BytesIO(p.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip).tobytes('png'))).convert('RGB')

cover = shot(page, 900 / page.rect.width)
cover.save(IMG / 'posters/cover.jpg', quality=84, optimize=True, progressive=True); webp(cover, 'posters/cover', 80)

# The three portraits in their printed hexagons. Each hexagon is cut on its own;
# the third runs off the printed page, so its missing sliver is filled in blush.
hexes = {'guru-ma': (14, 418, 164, 548), 'guru-swamiji': (136, 522, 281, 646), 'guru-swami': (-18, 572, 131, 700)}
for name, (x0, y0, x1, y1) in hexes.items():
    z = 4; w, h = round((x1 - x0) * z), round((y1 - y0) * z)
    im = shot(page, z, pymupdf.Rect(max(0, x0), y0, x1, y1))
    c = Image.new('RGB', (w, h), (205, 128, 131)); c.paste(im, (w - im.width, 0))
    if x0 < 0: c.paste(Image.new('RGB', (w - im.width + 4, h), c.getpixel((w - im.width + 8, h // 3))), (0, 0))
    m = Image.new('L', (w, h)); q = .25
    ImageDraw.Draw(m).polygon([(w * q, 2), (w * (1 - q), 2), (w - 2, h / 2), (w * (1 - q), h - 2), (w * q, h - 2), (2, h / 2)], fill=255)
    c.putalpha(m); webp(c, name, 86)

# The dove and Lady Justice are vectors: draw each path alone, black on white.
def vector(bbox, name, zoom):
    tmp = pymupdf.open(); p = tmp.new_page(width=720, height=842); s = p.new_shape()
    for d in page.get_drawings():
        if [round(v) for v in d['rect']] == bbox and d.get('fill_opacity') == 1.0:
            for it in d['items']:
                if it[0] == 'l': s.draw_line(it[1], it[2])
                elif it[0] == 'c': s.draw_bezier(*it[1:5])
                elif it[0] == 're': s.draw_rect(it[1])
                elif it[0] == 'qu': s.draw_quad(it[1])
            s.finish(fill=(0, 0, 0), color=None, even_odd=bool(d.get('even_odd')), closePath=False)
    s.commit(); g = shot(p, zoom).convert('L').point(lambda v: 255 - v)
    im = Image.new('RGBA', g.size, (205, 128, 131, 0)); im.putalpha(g); webp(trim(im), name, 88)
vector([295, 258, 708, 766], 'dove', 2.2)
vector([3, 1, 281, 241], 'justice', 3)

# The printed title, on its own, in the cover's blush.
for x in {i[0] for i in page.get_images()}: page.delete_image(x)
Z = 6; clip = pymupdf.Rect(105, 188, 490, 402); g = shot(page, Z, clip)
a = Image.new('L', g.size); gp, ap = g.load(), a.load()
for y in range(g.height):
    for x in range(g.width):
        r, gg, b = gp[x, y]; ap[x, y] = max(0, min(255, round(gg / 205 * 255)))
wm = Image.new('RGBA', g.size, (255, 226, 230, 0)); ImageDraw.Draw(a).rectangle((0, 0, 85 * Z, 82 * Z), fill=0); ImageDraw.Draw(a).rectangle((300 * Z, 0, g.width, 57 * Z), fill=0)  # neighbours' edges
wm.putalpha(a.point(lambda v: 0 if v < 10 else v)); wm = trim(wm); wm.thumbnail((1100, 1100), Image.LANCZOS)
webp(wm, 'wordmark', 90)
f = Image.new('RGBA', (192, 192)); ImageDraw.Draw(f).rounded_rectangle((0, 0, 191, 191), 40, fill=(131, 0, 0, 255))
k = Image.open(IMG / 'dove.webp'); k.thumbnail((160, 160)); f.alpha_composite(k, ((192 - k.width) // 2, (192 - k.height) // 2)); f.save(IMG / 'favicon.png', optimize=True)
