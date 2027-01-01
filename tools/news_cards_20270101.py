import sys
sys.path.insert(0,'src')
from PIL import Image, ImageDraw
from image import font, fit, hex2rgb, NAVY, WHITE, GOLD, GRAY, W, H

def base(color):
    img = Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
    d.polygon([(W-392,0),(W-216,0),(W,288),(W,512)],fill=WHITE)
    d.polygon([(W-380,0),(W-250,0),(W,330),(W,500)],fill=hex2rgb(color))
    d.polygon([(W-250,0),(W-228,0),(W,300),(W,330)],fill=hex2rgb("#FFFFFF"))
    f=font("bold",30); d.text((W-60-d.textlength("#襷ログ",font=f),H-70),"#襷ログ",font=f,fill=GRAY)
    return img,d

def card(color,sub,title,rows,catch,foot,out):
    img,d=base(color)
    d.text((60,50),sub,font=font("bold",40),fill=GOLD)
    d.text((60,100),title,font=fit(d,title,"black",62,760),fill=WHITE)
    d.line([(60,195),(780,195)],fill=GRAY,width=2)
    for i,(k,v,c) in enumerate(rows):
        y=220+i*95
        d.text((60,y),k,font=font("bold",30),fill=GRAY)
        d.text((60,y+38),v,font=fit(d,v,"black",42,1000),fill=c)
    d.text((60,H-108),catch,font=fit(d,catch,"black",34,900),fill=GOLD)
    d.text((60,H-55),foot,font=font("bold",22),fill=GRAY)
    img.save(out)



card("#862633","あす1/2 第103回箱根駅伝 4区","4区の壁は1時間0分00秒",
     [("区間記録（第99回）","1時間0分00秒　Y.ヴィンセント（当時東京国際大）",WHITE),
      ("前回 区間賞・日本人最高","1時間0分01秒　鈴木琉胤（早大・当時1年）",GOLD),
      ("今回の区間エントリー（12/29発表）","早大の4区は1年の増子陽太（学法石川）",WHITE)],
     "前回は区間記録まであと1秒。壁は破られるか",
     "月刊陸上競技の報道より（2026/1/3・12/29掲載）",
     "posts/hakone_4ku_kabe.png")
