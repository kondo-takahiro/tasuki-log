import sys
sys.path.insert(0,'src')
from PIL import Image, ImageDraw
from image import font, fit, NAVY, WHITE, GOLD, GRAY, W, H

img = Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
d.text((60,40),"第34回 全国中学校駅伝（滋賀）",font=font("bold",34),fill=GOLD)
d.text((60,88),"京山が4連覇 木瀬はV2",font=font("black",62),fill=WHITE)
d.line([(60,180),(W-60,180)],fill=GRAY,width=2)
cols=[("女子 5区間12km",[("1","京山（岡山）","42:06"),("2","本城陸上クラブ（福岡）","42:37"),("3","速星（富山）","42:41")]),
      ("男子 6区間18km",[("1","木瀬（群馬）","57:15"),("2","西那須野（栃木）","57:45"),("3","八本松（広島）","58:05")])]
for c,(title,rows) in enumerate(cols):
    x=60+c*(W//2-30)
    d.text((x,205),title,font=font("bold",30),fill=GRAY)
    for i,(r,n,t) in enumerate(rows):
        y=255+i*82
        d.text((x,y),r,font=font("black",48),fill=GOLD if r=="1" else WHITE)
        d.text((x+50,y+4),n,font=fit(d,n,"black",34,W//2-130),fill=WHITE)
        d.text((x+50,y+46),t,font=font("bold",26),fill=GRAY)
d.text((60,H-105),"女子4連覇は史上2校目",font=font("black",34),fill=GOLD)
d.text((60,H-55),"2026.12.13 希望が丘文化公園　出典：月刊陸上競技・共同通信",font=font("bold",22),fill=GRAY)
f=font("bold",30); d.text((W-60-d.textlength("#襷ログ",font=f),H-60),"#襷ログ",font=f,fill=GRAY)
img.save("posts/zenchu_ekiden.png")
