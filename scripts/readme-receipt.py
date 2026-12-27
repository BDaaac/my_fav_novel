"""Печатает чек для README: .github/readme/*.webp.

Нужны Python с Pillow и segno, а также Chrome (набирает текст).
Запуск из корня: python scripts/readme-receipt.py
Числа берутся из ITEMS, «итого» считается само.
"""
import base64, io, os, pathlib, subprocess, tempfile
import segno
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageOps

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
HEAD_H, ITEM_H, TOTAL_H = 246, 216, 400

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
.item p{margin-top:9px}
.item i{position:absolute;left:310px;bottom:16px;font:18px 'PT Mono'}
.item i b,.sum b{display:inline;font-size:50px;line-height:.8;margin-right:8px}
.total{height:400px;padding:30px 28px 0}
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
        s += f"<section class=item><b>{title}</b><p>{kind}</p><i><b>{n}</b>досье</i></section>"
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


def engraving(name):
    """Кадр кассеты точками, как печатает термоголовка."""
    im = Image.open(f"public/art/vhs/{name}.webp").convert("RGB")
    r, g, b = im.split()
    im = ImageChops.lighter(ImageChops.lighter(r, g), b)  # кадры одноцветные: яркость в самом сильном канале
    im = ImageOps.autocontrast(im.crop((16, 16, 1008, 752)).resize((288, 216), Image.LANCZOS), cutoff=(4, 2))
    im = ImageEnhance.Sharpness(im.point(lambda v: int(255 * (v / 255) ** 0.8))).enhance(2.2)
    return im.convert("1").convert("L").resize((576, 432), Image.NEAREST)


def ink(mask, paper):
    """mask: чёрное — краска, белое — бумага."""
    return Image.composite(Image.new("RGB", mask.size, paper), Image.new("RGB", mask.size, INK), mask).convert("RGBA")


def torn(im, top):
    """Край, оторванный о зубчики принтера."""
    a = Image.new("L", im.size, 255)
    d, (w, h), t = ImageDraw.Draw(a), im.size, 24
    for x in range(0, w, t):
        y = 0 if top else h
        d.polygon([(x, y), (x + t, y), (x + t // 2, 14 if top else h - 15)], fill=0)
    im.putalpha(a)
    return im


def save(im, name):
    im.quantize(16, dither=Image.Dither.NONE).convert("RGBA").save(OUT / f"{name}.webp", lossless=True, method=6)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    text = shoot()
    y = HEAD_H * 2
    head = torn(ink(text.crop((0, 0, W * 2, y)), PAPER), True)
    blank = torn(Image.new("RGBA", head.size, PAPER), True)
    # шапка печатается построчно один раз и остаётся; первый кадр готовый, его видят те, у кого анимация выключена
    frames, n = [head], 26
    for k in range(n + 1):
        f = blank.copy()
        cut = head.height * k // n
        if cut:
            f.paste(head.crop((0, 0, W * 2, cut)), (0, 0))
        frames.append(f)
    frames[0].save(OUT / "head.webp", save_all=True, append_images=frames[1:], duration=[40, 350] + [70] * (n - 1) + [4000], loop=1, lossless=True, method=6)

    for slug, _, _, _, paper, still in ITEMS:
        m = text.crop((0, y, W * 2, y + ITEM_H * 2))
        m.paste(engraving(still), (0, 0))
        save(ink(m, paper), slug)
        y += ITEM_H * 2

    m = text.crop((0, y, W * 2, y + TOTAL_H * 2))
    buf = io.BytesIO()
    q = segno.make(URL, error="m", micro=False)
    q.save(buf, kind="png", scale=400 // q.symbol_size(border=0)[0], border=0)
    m.paste(Image.open(buf).convert("L"), (56, 284))
    save(torn(ink(m, PAPER), False), "total")


main()
