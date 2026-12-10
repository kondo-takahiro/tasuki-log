import sys
sys.path.insert(0,'src')
from PIL import Image, ImageDraw
from image import font, fit, NAVY, WHITE, GOLD, GRAY
W,H=1200,1350
rows=[("青山学院大","折田壮太③","前回10区・優勝のゴールテープ"),
("早稲田大","佐々木哲②","関東・日本インカレ3000m障害V"),
("中央大","簡子傑①","アジア大会1500m台湾代表"),
("中央大","七枝直③","前回7区"),
("駒澤大","菅谷希弥③","前回9区"),
("駒澤大","衣川勇太②","前回8区"),
("順天堂大","荒牧琢登④","駅伝主将"),
("順天堂大","大野聖登④","全日本1区7位"),
("東京農業大","梅原悠良③","前回6区"),
("東京農業大","内田温規④","前回7区"),
("神奈川大","滝本朗史④","2年連続で復路を走った"),
("大東文化大","E.キプロップ","全日本6区"),
("城西大","山本聖也①","出雲1区")]
img=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
d.text((60,50),"箱根駅伝 チームエントリー",font=font("bold",38),fill=GRAY)
d.text((60,100),"登録外となった主な選手",font=font("black",64),fill=WHITE)
d.line([(60,200),(W-60,200)],fill=GRAY,width=2)
for i,(s,n,r) in enumerate(rows):
    y=220+i*79
    d.text((60,y),s,font=font("bold",26),fill=GOLD)
    d.text((60,y+27),n,font=font("black",36),fill=WHITE)
    d.text((440,y+31),r,font=fit(d,r,"bold",31,700),fill=WHITE)
    if i<len(rows)-1: d.line([(60,y+77),(W-60,y+77)],fill=(40,55,85),width=1)
d.text((60,H-70),"丸数字は学年。出典：各社報道（12/10）",font=font("bold",22),fill=GRAY)
f=font("bold",30); d.text((W-60-d.textlength("#襷ログ",font=f),H-75),"#襷ログ",font=f,fill=GRAY)
img.save("posts/entry_out.png")
