"""襷ログ 出場校ランキング画像（1200x1500、横棒グラフ）

使い方: python3 src/ranking.py data/ranking_10000m.json out.png
JSON: {"title": "...", "subtitle": "...", "note": "...", "sample": false,
       "rows": [{"school": "中央大学", "time": "28:02.15"}, ...]}
色は data/schools.json のタスキの色を使う
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from image import GOLD, GRAY, NAVY, WHITE, fit, font, hex2rgb  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 1500


def secs(t):
    m, s = t.split(":")
    return int(m) * 60 + float(s)


def short(name):
    return name.replace("大学", "大").replace("大學", "大")


def make(spec, out):
    colors = {e["school"]: (e["color"], e.get("stripe", "#FFFFFF"))
              for e in json.loads((ROOT / "data/schools.json").read_text(encoding="utf-8"))["schedule"]}
    rows = sorted(spec["rows"], key=lambda r: secs(r["time"]))
    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    d.text((60, 45), spec["title"], font=fit(d, spec["title"], "black", 56, 1080), fill=WHITE)
    d.text((60, 120), spec.get("subtitle", ""), font=font("bold", 28), fill=GRAY)

    top, bottom = 190, H - 110
    n = len(rows)
    row_h = (bottom - top) / n
    bar_h = min(46, row_h * 0.72)
    x0, x1 = 330, 960  # 棒の範囲
    lo, hi = secs(rows[0]["time"]), secs(rows[-1]["time"])
    span = max(hi - lo, 1)
    name_f, rank_f, time_f = font("bold", 30), font("black", 30), font("bold", 30)

    for i, r in enumerate(rows):
        y = top + i * row_h + (row_h - bar_h) / 2
        cy = y + bar_h / 2
        c, stripe = colors.get(r["school"], ("#C81E2D", "#FFFFFF"))
        # 速いほど長い棒（最下位でも少し長さを残す）
        w = (x1 - x0) * (0.25 + 0.75 * (hi - secs(r["time"])) / span)
        d.text((60, cy), f"{i + 1}", font=rank_f, fill=GOLD if i < 3 else GRAY, anchor="lm")
        d.text((115, cy), short(r["school"]), font=name_f, fill=WHITE, anchor="lm")
        d.rectangle([x0 - 2, y - 2, x0 + w + 2, y + bar_h + 2], fill=WHITE)
        d.rectangle([x0, y, x0 + w, y + bar_h], fill=hex2rgb(c))
        d.rectangle([x0, y + bar_h * 0.42, x0 + w, y + bar_h * 0.58], fill=hex2rgb(stripe))
        m, s = r["time"].split(":")
        d.text((x0 + w + 16, cy), f"{int(m)}分{float(s):05.2f}秒", font=time_f,
               fill=GOLD if i < 3 else WHITE, anchor="lm")

    d.text((60, H - 70), spec.get("note", ""), font=fit(d, spec.get("note", ""), "bold", 22, 900), fill=GRAY)
    f = font("bold", 30)
    d.text((W - 60 - d.textlength("#襷ログ", font=f), H - 75), "#襷ログ", font=f, fill=GRAY)

    if spec.get("sample"):
        wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wd = ImageDraw.Draw(wm)
        wd.text((W / 2, H / 2), "サンプル（数値は仮）", font=font("black", 110),
                fill=(255, 255, 255, 70), anchor="mm")
        img = Image.alpha_composite(img.convert("RGBA"), wm.rotate(25)).convert("RGB")
    img.save(out)
    return out


if __name__ == "__main__":
    make(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2])
