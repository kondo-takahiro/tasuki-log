"""手動投稿：data/schools.json の大学の画像を付けて、指定した文章を投稿する
環境変数: SCHOOL_DATE（どの大学の画像か）, DAYS（画像の残り日数）, TEXT（本文）, DELETE_ID（消す投稿のID、任意）
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import image  # noqa: E402
import requests  # noqa: E402
import x_post  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
if os.environ.get("IMAGE"):
    img = str(ROOT / os.environ["IMAGE"])  # リポジトリに置いた画像をそのまま使う
else:
    data = json.loads((ROOT / "data/schools.json").read_text(encoding="utf-8"))
    e = next(x for x in data["schedule"] if x["date"] == os.environ["SCHOOL_DATE"])
    img = image.make(int(os.environ["DAYS"]), e["school"], e["stats"], e.get("catch", ""), "manual.png",
                     color=e["color"], stripe=e.get("stripe", "#FFFFFF"))
text = os.environ["TEXT"].replace("\\n", "\n")
print(text)
pid = x_post.post(text, img)
print("投稿しました: https://x.com/i/web/status/" + pid)
if os.environ.get("DELETE_ID"):
    r = requests.delete("https://api.x.com/2/tweets/" + os.environ["DELETE_ID"], timeout=30,
                        headers={"Authorization": f"Bearer {x_post.access_token()}"})
    print("古い投稿の削除:", r.status_code, r.text[:200])
