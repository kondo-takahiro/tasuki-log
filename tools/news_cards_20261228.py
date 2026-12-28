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

card("#C81E2D","マラソン・引退表明","岩出玲亜が現役引退へ",
     [("自己ベスト","2時間23分52秒（2019年 名古屋ウィメンズ）",GOLD),
      ("初マラソン","2014年 横浜国際女子 2時間27分21秒で3位",WHITE),
      ("所属","デンソー（2025年からプレイングコーチ）",WHITE)],
     "ラストレースは3/14 名古屋ウィメンズ",
     "1/10 東京ニューイヤーハーフにも出場予定",
     "posts/iwade_intai.png")

card("#1E4E9C","箱根駅伝 復路（1/3）","大手町での観戦に注意",
     [("混雑の予想","11時〜15時ごろ（ゴール〜報告会）",GOLD),
      ("地下鉄","E1・E2など一部出入口を時間帯で閉鎖",WHITE),
      ("歩道","混雑によって入場規制の可能性",WHITE)],
     "沿道で見られないことも。テレビ観戦も検討を",
     "関東学連の呼びかけ",
     "posts/otemachi_chui.png")
