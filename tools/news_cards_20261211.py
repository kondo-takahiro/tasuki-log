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

# 1) MGC参加資格の変更
img,d=base("#E8BE5C","#FFFFFF")
d.text((60,55),"NEWS",font=font("black",44),fill=GOLD)
d.text((60,120),"MGC男子 出場条件を変更",font=font("black",64),fill=WHITE)
d.text((60,205),"福岡国際マラソン中止を受け",font=font("black",48),fill=WHITE)
d.line([(60,290),(760,290)],fill=GRAY,width=2)
d.text((60,315),"G1大会の日本人順位",font=font("bold",34),fill=GRAY)
d.text((60,365),"6位以内",font=font("black",60),fill=GRAY)
d.text((330,365),"→",font=font("black",60),fill=GOLD)
d.text((430,365),"8位以内",font=font("black",60),fill=GOLD)
d.text((60,450),"記録条件 2時間9分00秒以内は変わらず",font=font("bold",30),fill=WHITE)
d.text((60,500),"対象：別府大分毎日（2/7）・大阪（2/28）・東京（3/7）",font=fit(d,"対象：別府大分毎日（2/7）・大阪（2/28）・東京（3/7）","bold",28,1000),fill=WHITE)
d.text((60,H-55),"日本陸連 12/10発表",font=font("bold",22),fill=GRAY)
img.save("posts/mgc_change.png")

# 2) 創価大 壮行会
img,d=base("#E60012","#3D4FC0")
d.text((60,55),"NEWS",font=font("black",44),fill=GOLD)
d.text((60,120),"創価大が壮行会",font=font("black",64),fill=WHITE)
d.text((60,205),"10回目の箱根へ",font=font("black",56),fill=WHITE)
d.line([(60,300),(760,300)],fill=GRAY,width=2)
for i,(k,v) in enumerate([("過去最高","2位"),("前回","8位"),("今季全日本","3位（過去最高）")]):
    y=330+i*72
    d.text((60,y),k,font=font("bold",34),fill=GRAY)
    d.text((300,y),v,font=font("black",40),fill=WHITE)
d.text((60,H-55),"第103回箱根駅伝 2027.1.2-3",font=font("bold",22),fill=GRAY)
img.save("posts/soka_sokokai.png")
