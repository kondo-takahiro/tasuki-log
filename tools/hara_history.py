"""原晋監督の歩み（年表画像）"""
import sys
sys.path.insert(0, 'src')
from PIL import Image, ImageDraw
from image import font, fit, hex2rgb, NAVY, WHITE, GOLD, GRAY

W, H = 1200, 1500
GREEN = hex2rgb("#00A95F")
rows = [
    ("2004", "中国電力の営業マンから青学大の監督に就任", None),
    ("2008", "関東学連選抜を率いて箱根4位", None),
    ("2009", "青学大を33年ぶりの箱根駅伝へ", None),
    ("2015", "箱根 初優勝", "V1"),
    ("2016", "箱根 2連覇", "V2"),
    ("2017", "箱根 3連覇・大学駅伝3冠", "V3"),
    ("2018", "箱根 4連覇", "V4"),
    ("2019", "箱根 2位", None),
    ("2020", "箱根 優勝", "V5"),
    ("2021", "箱根 4位", None),
    ("2022", "箱根 優勝", "V6"),
    ("2023", "箱根 3位", None),
    ("2024", "箱根 優勝", "V7"),
    ("2025", "箱根 2連覇", "V8"),
    ("2026", "箱根 3連覇（同じ大学で2度目）", "V9"),
    ("2027", "ラストの箱根　4連覇・V10へ", "?"),
]
img = Image.new("RGB", (W, H), NAVY)
d = ImageDraw.Draw(img)
# 襷
d.polygon([(W - 312, 0), (W - 176, 0), (W, 230), (W, 410)], fill=WHITE)
d.polygon([(W - 300, 0), (W - 200, 0), (W, 262), (W, 400)], fill=GREEN)
d.text((60, 45), "青山学院大", font=font("bold", 36), fill=GRAY)
d.text((60, 92), "原晋監督の歩み", font=font("black", 76), fill=WHITE)
d.text((60, 190), "第103回箱根駅伝を最後に退任へ（2004年就任・23年目）", font=font("bold", 28), fill=GRAY)

top, step = 262, 72
x_line = 215
d.line([(x_line, top + 18), (x_line, top + step * (len(rows) - 1) + 18)], fill=(70, 90, 125), width=4)
for i, (y, t, v) in enumerate(rows):
    cy = top + i * step + 18
    win = v and v != "?"
    last = v == "?"
    col = GOLD if win else (GREEN if last else WHITE)
    d.text((60, cy), y, font=font("black", 36), fill=col, anchor="lm")
    r = 12 if (win or last) else 8
    d.ellipse([x_line - r, cy - r, x_line + r, cy + r], fill=col if (win or last) else GRAY)
    d.text((255, cy), t, font=fit(d, t, "black" if (win or last) else "bold", 36, 760), fill=col if (win or last) else WHITE, anchor="lm")
    if v:
        bw = 90
        bx = W - 60 - bw
        d.rounded_rectangle([bx, cy - 24, bx + bw, cy + 24], radius=12, fill=GOLD if win else GREEN)
        d.text((bx + bw / 2, cy), v if win else "V10?", font=font("black", 28 if win else 24), fill=NAVY, anchor="mm")

d.text((60, H - 70), "箱根駅伝の優勝9回（2015年以降の12大会で9回）。出典：各社報道", font=font("bold", 22), fill=GRAY)
f = font("bold", 30)
d.text((W - 60 - d.textlength("#襷ログ", font=f), H - 75), "#襷ログ", font=f, fill=GRAY)
img.save("posts/hara_history.png")
