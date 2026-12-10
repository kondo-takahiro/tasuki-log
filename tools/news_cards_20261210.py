import sys
sys.path.insert(0,'src')
from PIL import Image, ImageDraw
from image import font, fit, hex2rgb, NAVY, WHITE, GOLD, GRAY, W, H

def base(color, stripe):
    img = Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
    d.polygon([(W-392,0),(W-216,0),(W,288),(W,512)],fill=WHITE)
    d.polygon([(W-380,0),(W-250,0),(W,330),(W,500)],fill=hex2rgb(color))
    d.polygon([(W-250,0),(W-228,0),(W,300),(W,330)],fill=hex2rgb(stripe))
    f=font("bold",30); d.text((W-60-d.textlength("#襷ログ",font=f),H-70),"#襷ログ",font=f,fill=GRAY)
    return img,d

# 1) 原監督
img,d=base("#00A95F","#FFFFFF")
d.text((60,55),"NEWS",font=font("black",44),fill=GOLD)
d.text((60,120),"青山学院大・原晋監督",font=font("black",64),fill=WHITE)
d.text((60,205),"第103回箱根駅伝を最後に退任へ",font=font("black",56),fill=WHITE)
d.line([(60,300),(760,300)],fill=GRAY,width=2)
for i,(k,v) in enumerate([("就任","2004年（今季で23年目）"),("箱根","優勝9回"),("最後の箱根","4連覇・通算10勝目に挑む")]):
    y=330+i*72
    d.text((60,y),k,font=font("bold",34),fill=GRAY)
    d.text((300,y),v,font=font("black",40),fill=WHITE)
d.text((60,H-55),"第103回箱根駅伝 2027.1.2-3",font=font("bold",22),fill=GRAY)
img.save("posts/hara_tainin.png")

# 2) エントリー上位
img,d=base("#C81E2D","#FFFFFF")
d.text((60,50),"チームエントリー発表",font=font("bold",40),fill=GRAY)
d.text((60,100),"10000m 上位10人平均",font=font("black",62),fill=WHITE)
rows=[("1","中央大","28分01秒10",GOLD),("2","青山学院大","28分09秒86",GOLD),("3","國學院大","28分25秒74",GOLD),("21","早稲田大","29分05秒60",WHITE)]
for i,(r,n,t,c) in enumerate(rows):
    y=205+i*84+(12 if r=="21" else 0)
    d.text((60,y),r,font=font("black",50),fill=c)
    d.text((170,y+4),n,font=font("black",50),fill=WHITE)
    d.text((520,y+4),t,font=font("black",50),fill=c)
d.text((60,H-100),"関東学生連合を含む21チーム中。早稲田大は出雲・全日本を制し3冠に挑む",font=fit(d,"関東学生連合を含む21チーム中。早稲田大は出雲・全日本を制し3冠に挑む","bold",24,1000),fill=GRAY)
d.text((60,H-55),"第103回箱根駅伝 2027.1.2-3",font=font("bold",22),fill=GRAY)
img.save("posts/entry_top3.png")
