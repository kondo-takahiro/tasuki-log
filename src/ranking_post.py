"""ランキング画像を作って投稿する
環境変数: RANKING_FILE（JSON）, TEXT（本文、改行は \n）, DRY_RUN=1 で投稿しない
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ranking  # noqa: E402

spec = json.loads(Path(os.environ["RANKING_FILE"]).read_text(encoding="utf-8"))
img = ranking.make(spec, "ranking.png")
text = os.environ["TEXT"].replace("\\n", "\n")
print(text)
if os.environ.get("DRY_RUN") == "1":
    print("DRY_RUN のため投稿しません")
else:
    import x_post
    print("投稿しました: https://x.com/i/web/status/" + x_post.post(text, img))
