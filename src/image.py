"""襷ログ 箱根カウントダウン画像（1200x675）"""
import glob
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 675
NAVY = (14, 27, 52)
WHITE = (255, 255, 255)
GOLD = (232, 190, 92)
GRAY = (170, 182, 200)


def _find_font(weight):
    pats = [
        f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc",
        f"/usr/share/fonts/**/NotoSansCJK*-{weight}.ttc",
        f"/usr/share/fonts/**/NotoSansCJKjp-{weight}.otf",
    ]
    for p in pats:
        hits = glob.glob(p, recursive=True)
        if hits:
            return hits[0]
    raise FileNotFoundError(f"Noto Sans CJK {weight} が見つかりません")


BLACK_FONT = None
BOLD_FONT = None


def font(kind, size):
    global BLACK_FONT, BOLD_FONT
    if BLACK_FONT is None:
        BOLD_FONT = _find_font("Bold")
        try:
            BLACK_FONT = _find_font("Black")
        except FileNotFoundError:
            BLACK_FONT = BOLD_FONT
    path = BLACK_FONT if kind == "black" else BOLD_FONT
    return ImageFont.truetype(path, size, index=0)  # ttc の index 0 = 日本語


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def fit(d, text, kind, size, max_w):
    """横幅に収まるまで文字を小さくする"""
    while size > 20:
        f = font(kind, size)
        if d.textlength(text, font=f) <= max_w:
            return f
        size -= 2
    return font(kind, size)


def make(days, title, stats, catch, out, color="#C81E2D", stripe="#FFFFFF", label="今日の注目"):
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # 襷：外側に白いふち → 本体 → 内側のライン
    d.polygon([(W - 392, 0), (W - 216, 0), (W, 288), (W, 512)], fill=WHITE)
    d.polygon([(W - 380, 0), (W - 250, 0), (W, 330), (W, 500)], fill=hex2rgb(color))
    d.polygon([(W - 250, 0), (W - 228, 0), (W, 300), (W, 330)], fill=hex2rgb(stripe))

    d.text((60, 50), "箱根駅伝まで", font=font("bold", 46), fill=GRAY)
    d.text((60, 105), "あと", font=font("black", 80), fill=WHITE)
    num_f = font("black", 230)
    nx = 230
    d.text((nx, 25), str(days), font=num_f, fill=GOLD)
    nw = d.textlength(str(days), font=num_f)
    d.text((nx + nw + 15, 105), "日", font=font("black", 80), fill=WHITE)

    d.line([(60, 340), (760, 340)], fill=GRAY, width=2)
    d.text((60, 365), label, font=font("bold", 32), fill=GRAY)
    d.text((60, 405), title, font=fit(d, title, "black", 78, 760), fill=WHITE)

    if stats:
        s = "／".join(stats)
        d.text((60, 515), s, font=fit(d, s, "bold", 34, 900), fill=WHITE)
    if catch:
        d.text((60, 565), catch, font=fit(d, catch, "black", 38, 900), fill=GOLD)

    f = font("bold", 30)
    tag = "#襷ログ"
    d.text((W - 60 - d.textlength(tag, font=f), H - 70), tag, font=f, fill=GRAY)
    d.text((60, H - 55), "第103回箱根駅伝 2027.1.2-3", font=font("bold", 22), fill=GRAY)
    img.save(out)
    return out
