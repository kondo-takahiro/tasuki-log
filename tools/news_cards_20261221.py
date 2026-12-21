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
        # 襷の斜めの帯に重ならない幅に収める
        d.text((60,y),k,font=font("bold",30),fill=GRAY)
        d.text((60,y+38),v,font=fit(d,v,"black",42,780 if i==0 else 860 if i==1 else 960),fill=c)
    d.text((60,H-108),catch,font=fit(d,catch,"black",34,900),fill=GOLD)
    d.text((60,H-55),foot,font=font("bold",22),fill=GRAY)
    img.save(out)


card("#5E3C8F","駒澤大 箱根駅伝に向けた取材会（12/20）","目標は3位以内、山に自信",
     [("5区の軸　安原海晴（4年）","前回も5区を経験",GOLD),
      ("6区の候補　牟田凜太（2年）","山下りで区間賞を狙う",WHITE),
      ("山の2人は卒業","山川拓馬（5区2度）・伊藤蒼唯（6区3度）",WHITE)],
     "藤田監督は新しい山の2人に期待を寄せた",
     "第103回箱根駅伝は1/2・3　出典：東スポWEB、デイリースポーツほか",
     "posts/komazawa_yama.png")
card("#009B63","大東文化大 来春の入部予定者（長距離）","都大路Vの埼玉栄から利根川悠樹",
     [("利根川悠樹（埼玉栄）","20日の全国高校駅伝で2区・優勝",GOLD),
      ("中山大地（城西）","5000m 14分15秒79",WHITE),
      ("中川拓海（豊川）／ 渡邉煌征（富士宮北）","14分23秒36 ／ 14分26秒47",WHITE)],
     "スポーツ推薦の前期合格者は11人",
     "12/20発表。記録は5000mの自己記録　出典：月刊陸上競技",
     "posts/daito_shinnyusei.png")
