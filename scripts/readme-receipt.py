"""Печатает чек для README: .github/readme/*.webp.

Нужны Python с Pillow, numpy и segno, а также Chrome (набирает текст).
Запуск из корня: python scripts/readme-receipt.py
Числа берутся из ITEMS, «итого» считается само.
"""
import io, math, os, pathlib, random, subprocess, tempfile
import numpy as np
import segno
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

URL = "https://bdaaac.github.io/my_fav_novel/"
CHROME = os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe")
OUT = pathlib.Path(".github/readme")
W = 576  # ширина ленты в точках термопринтера; файлы вдвое крупнее
INK = (23, 18, 20)
PAPER = "#ffd52e"

# файл, название, как устроен архив, досье, цвет бумаги, кадр
ITEMS = [
    ("escape-hotel", "Побег<br>из отеля", "Картотека гостей", 10, "#ff8f33", "escape-hotel-still"),
    ("reverend-gu", "Преподобный<br>Гу", "Свиток на пять томов", 152, "#9fbce0", "reverend-gu-still"),
    ("my-house-of-horrors", "Мой дом<br>ужасов", "Доска с уликами", 35, "#d9d5bf", "my-house-of-horrors-still"),
    ("baccano", "Шумиха!", "Справки агентства", 27, "#3cc795", "baccano-still-anime"),
    ("passivki", "Пассивки", "Таблички летописца", 27, "#f55a42", "passivki-still-lake"),
    ("lord-of-mysteries", "Повелитель<br>тайн", "Оккультный архив", 20, "#b592f3", "lord-of-mysteries-still"),
    ("avatar-king", "Аватар<br>короля", "Монитор C-47", 25, "#c5e024", "avatar-king-still"),
    ("ghost-work", "Работа<br>с призраками", "Личные дела на VHS", 43, "#a9dfbf", "ghost-work-still-mask"),
]
# что живёт в кадре: область в точках гравюры 288x216, способ, длительности кадров в мс
ALIVE = {
    "escape-hotel": ((166, 112, 192, 162), "fire", [130] * 10),
    "reverend-gu": ((40, 14, 66, 66), "fire", [150] * 10),
    "my-house-of-horrors": ((148, 96, 176, 194), "vanish", [2600, 90, 110, 90, 1500, 90, 110, 90]),
    "baccano": ((180, 118, 262, 216), "lights", [110] * 12),
    "passivki": ((150, 130, 288, 176), "water", [170] * 10),
    "lord-of-mysteries": ((26, 28, 62, 92), "fire", [140] * 10),
    "avatar-king": ((78, 26, 172, 118), "scan", [90] * 14),
    "ghost-work": ((24, 53, 79, 107), "noise", [90] * 8),
}
HEAD_H, ITEM_H, TOTAL_H = 246, 216, 480
MIX = 22  # на столько точек цвет бумаги заходит в соседнюю позицию
MELT = 130  # на стольких точках низ чека рассыпается в страницу

CSS = """
@import url('https://fonts.googleapis.com/css2?family=PT+Mono&family=Sofia+Sans+Extra+Condensed:wght@900&display=block');
*{margin:0;box-sizing:border-box}
body{width:576px;background:#fff;color:#000;font:18px/1.25 'PT Mono';-webkit-text-stroke:.45px #000}
b{font:900 50px/.9 'Sofia Sans Extra Condensed';-webkit-text-stroke:0;letter-spacing:-.005em}
section{position:relative;overflow:hidden}
.head{height:246px;padding:44px 28px 0}
.head b{display:block;font-size:113px;line-height:.86;white-space:nowrap;letter-spacing:-.012em}
.head p{margin-top:24px;font-size:21px}
.item{height:216px;padding:22px 0 0 310px;white-space:nowrap}
.item b{display:block}
.item .one{font-size:69px;line-height:.98;padding-bottom:14px}
.item p{margin-top:9px}
.item i{position:absolute;left:310px;bottom:16px;font:18px 'PT Mono'}
.item i b,.sum b{display:inline;font-size:50px;line-height:.8;margin-right:8px}
.total{height:480px;padding:30px 28px 0}
.sum{display:flex;justify-content:space-between;align-items:baseline;white-space:nowrap}
.sum b{font-size:88px;margin:0}
.total .go{position:absolute;left:256px;top:138px;right:20px}
.go b{font-size:54px;display:block;white-space:nowrap}
.go p{margin-top:16px}
"""


def html():
    s = f"<meta charset=utf8><style>{CSS}</style>"
    s += "<section class=head><b>Архив новелл</b><p>Прокат прочитанного. На каждой кассете<br>одна новелла и досье её героев.</p></section>"
    for _, title, kind, n, _, _ in ITEMS:
        s += f"<section class=item><b{'' if '<br>' in title else ' class=one'}>{title}</b><p>{kind}</p><i><b>{n}</b>досье</i></section>"
    s += (f"<section class=total><div class=sum><b>Итого</b><b>{sum(i[3] for i in ITEMS)} досье</b></div>"
          "<div class=go><b>Открыть архив</b><p>Нажмите или наведите камеру.</p>"
          "<p>В досье спойлеры. Возврату не подлежат.</p></div></section>")
    return s


def shoot():
    """Весь набранный текст одной картинкой 1152 px, только чёрное и белое."""
    h = HEAD_H + ITEM_H * len(ITEMS) + TOTAL_H
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        page, png = pathlib.Path(t, "r.html"), pathlib.Path(t, "r.png")
        page.write_text(html(), "utf8")
        subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", f"--user-data-dir={t}/p", "--force-device-scale-factor=2",
                        "--virtual-time-budget=8000", f"--window-size={W},{h}", f"--screenshot={png}", page.as_uri()],
                       check=True, capture_output=True, timeout=60)
        return Image.open(png).convert("L").point(lambda v: 255 if v > 140 else 0)


def without_tracking(a):
    """Убирает полосы трекинга VHS: тонкие светлые строки во всю ширину кадра."""
    a = a.astype(float)
    around = np.median(np.stack([np.roll(a, d, 0) for d in (-7, -6, -5, 5, 6, 7)]), 0)
    diff = a - around
    bad = (np.median(diff, 1) > 14) & ((diff > 8).mean(1) > 0.6)
    for y in np.where(bad)[0]:
        for row in range(max(0, y - 2), min(len(a), y + 3)):
            a[row] = around[row]
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def still(name):
    """Кадр кассеты в тонах, размером с печатную головку."""
    im = Image.open(f"public/art/vhs/{name}.webp").convert("RGB")
    im = without_tracking(np.array(im).max(2))  # кадры одноцветные: яркость в самом сильном канале
    im = ImageOps.autocontrast(im.crop((16, 16, 1008, 752)).resize((288, 216), Image.LANCZOS), cutoff=(4, 2))
    im = ImageEnhance.Sharpness(im.point(lambda v: int(255 * (v / 255) ** 0.8))).enhance(2.2)
    y = np.arange(216)
    edge = np.clip(np.minimum(y, 215 - y) / 20, 0, 1) ** 0.8  # к стыкам кадр уходит в темноту
    return Image.fromarray((np.array(im) * edge[:, None]).astype("uint8"))


def dots(im):
    """Тона превращаются в точки, как на термобумаге."""
    return im.convert("1").convert("L")


def stir(im, how, k, n, rnd):
    """Область кадра im в k-м из n кадров."""
    w, h = im.size
    if how == "fire":  # язычок дрожит и разгорается
        dx = round(1.4 * math.sin(k * 2.4))
        gain = 0.62 + 0.75 * rnd.random()
        out = im.point(lambda v: min(255, int(v * gain)))
        return ImageChops.offset(out, dx, 0) if abs(dx) else out
    if how == "vanish":  # моргнул свет, и в дверях никого
        seen = [1, 0.15, 1.6, 0.1, 0, 0.15, 1.6, 0.1][k]
        return im.point(lambda v: min(255, int(v * seen)))
    if how == "lights":  # мимо окон поезда летят фонари
        out, px = im.copy(), im.load()
        for y in range(h):
            wave = 0.55 + 0.75 * (0.5 + 0.5 * math.cos(2 * math.pi * (y / 34 - k / n * 2)))
            for x in range(w):
                if px[x, y] > 120:
                    out.putpixel((x, y), min(255, int(px[x, y] * wave)))
        return out
    if how == "water":  # рябь: строки ходят вбок, у берега слабее
        out = im.copy()
        for y in range(h):
            amp = 2.2 * math.sin(math.pi * y / h)
            row = im.crop((0, y, w, y + 1))
            out.paste(row, (round(amp * math.sin(2 * math.pi * (k / n + y / 11))), y))
        return out
    if how == "scan":  # по экрану сползает полоса развёртки
        out, px = im.copy(), im.load()
        at = (k / n) * (h + 30) - 15
        for y in range(h):
            add = int(120 * math.exp(-(((y - at) / 7) ** 2)))
            for x in range(w):
                if add > 3 and px[x, y] > 60:
                    out.putpixel((x, y), min(255, px[x, y] + add))
        return out
    # noise: телевизор без сигнала
    out = Image.new("L", im.size)
    out.putdata([rnd.choice((40, 110, 200, 255)) for _ in range(w * h)])
    mask = Image.new("L", im.size, 0)
    glass = [(8, 5), (20, 4), (40, 6), (47, 10), (49, 25), (48, 43), (44, 46), (28, 49), (11, 47), (6, 44), (5, 25), (6, 9)]
    ImageDraw.Draw(mask).polygon(glass, fill=255)  # выпуклое стекло кинескопа
    return Image.composite(out, im, mask)


def engravings(slug, name):
    base = still(name)
    plate = dots(base)
    box, how, times = ALIVE[slug]
    rnd = random.Random(slug)
    part = base.crop(box)
    soft = Image.new("L", part.size, 0)  # края области не движутся, чтобы не было видно рамки
    ImageDraw.Draw(soft).rectangle((3, 3, part.width - 4, part.height - 4), fill=255)
    soft = soft.filter(ImageFilter.GaussianBlur(2))
    out = []
    for k in range(len(times)):
        f = plate.copy()
        f.paste(dots(Image.composite(stir(part, how, k, len(times), rnd), part, soft)), box)
        out.append(f.resize((576, 432), Image.NEAREST))
    return out, times


def screen(h):
    """Порог для каждой точки ленты: по нему один цвет редеет и уступает место другому."""
    m = np.array([[0]])
    for _ in range(3):
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    m = (m + 0.5) / 64
    return np.tile(m, (h // 8 + 1, W // 8 + 1))[:h, :W]


def dots2x(on):
    return Image.fromarray((on * 255).astype("uint8")).resize((on.shape[1] * 2, on.shape[0] * 2), Image.NEAREST)


def ink(mask, paper, above=None, below=None):
    """mask: чёрное — краска, белое — бумага. На краях бумага смешивается с цветом соседей."""
    size, h = mask.size, mask.height // 2
    y, sc = np.arange(h)[:, None], screen(h)
    sheet = Image.new("RGB", size, paper)
    if above:
        sheet.paste(Image.new("RGB", size, above), (0, 0), dots2x(0.5 - y / MIX / 2 > sc))
    if below:
        sheet.paste(Image.new("RGB", size, below), (0, 0), dots2x(0.5 - (h - 1 - y) / MIX / 2 > sc))
    return Image.composite(sheet, Image.new("RGB", size, INK), mask).convert("RGBA")


def melted(im):
    """Низ чека редеет до отдельных точек и пропадает."""
    h = im.height // 2
    left = np.clip((h - np.arange(h)) / MELT, 0, 1)[:, None] ** 1.25
    im.putalpha(dots2x(left > screen(h)))
    return im


def torn(im):
    """Верхний край, оторванный о зубчики принтера."""
    a = Image.new("L", im.size, 255)
    d, w, t = ImageDraw.Draw(a), im.width, 24
    for x in range(0, w, t):
        d.polygon([(x, 0), (x + t, 0), (x + t // 2, 14)], fill=0)
    im.putalpha(a)
    return im


def save(im, name, more=(), **kw):
    if more:
        kw |= dict(save_all=True, append_images=list(more), loop=0)
    im.save(OUT / f"{name}.webp", lossless=True, method=6, **kw)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    text = shoot()
    y = HEAD_H * 2
    head = torn(ink(text.crop((0, 0, W * 2, y)), PAPER, below=ITEMS[0][4]))
    blank = torn(ink(Image.new("L", head.size, 255), PAPER, below=ITEMS[0][4]))
    # шапка печатается построчно один раз и остаётся; первый кадр готовый, его видят те, у кого анимация выключена
    frames, n = [head], 26
    for k in range(1, n + 1):
        f = blank.copy()
        cut = 80 + (head.height - 80) * k // n
        if cut:
            f.paste(head.crop((0, 0, W * 2, cut)), (0, 0))
        frames.append(f)
    frames[0].save(OUT / "head.webp", save_all=True, append_images=frames[1:], duration=[40] + [60] * (n - 1) + [4000], loop=1, lossless=True, method=6)

    papers = [PAPER, *(i[4] for i in ITEMS), PAPER]
    for n, (slug, _, _, _, paper, name) in enumerate(ITEMS):
        m = text.crop((0, y, W * 2, y + ITEM_H * 2))
        plates, times = engravings(slug, name)
        frames = []
        for p in plates:
            m.paste(p, (0, 0))
            frames.append(ink(m, paper, papers[n], papers[n + 2]).convert("RGB"))
        save(frames[0], slug, frames[1:], duration=times)
        y += ITEM_H * 2

    m = text.crop((0, y, W * 2, y + TOTAL_H * 2))
    buf = io.BytesIO()
    q = segno.make(URL, error="m", micro=False)
    q.save(buf, kind="png", scale=400 // q.symbol_size(border=0)[0], border=0)
    m.paste(Image.open(buf).convert("L"), (56, 284))
    save(melted(ink(m, PAPER, above=ITEMS[-1][4])), "total")


main()
