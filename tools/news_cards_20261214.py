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

card("#2A2C7A","東洋大が壮行会（12/14）","目標はシード権奪還と上位",
     [("前回","14位（20年続いたシードが途切れる）",WHITE),
      ("今季","予選会をトップ通過",GOLD),
      ("キーマン","宮崎優③・松井海斗③",WHITE)],
     "2012年の大学ベスト10時間51分36秒の更新も狙う",
     "丸数字は学年。第103回箱根駅伝 2027.1.2-3",
     "posts/toyo_soukoukai.png")

card("#D7262E","順天堂大が会見（12/14）","20年ぶり総合優勝へ",
     [("前回","総合3位",GOLD),
      ("エントリー","箱根経験者8人／1年生はなし",WHITE),
      ("4度目の箱根","吉岡大翔④（前回2区）",WHITE)],
     "最後の総合優勝は2007年（第83回）",
     "丸数字は学年。第103回箱根駅伝 2027.1.2-3",
     "posts/juntendo_kaiken.png")
