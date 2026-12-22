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


# 城西大（前回優勝）の色
card("#FFD400","大学対校男女混合駅伝（2027年2月21日）","出場22チームが決定",
     [("初出場","東京農業大・京都大・慶應義塾大",GOLD),
      ("前回優勝","城西大（全区間区間賞で初V）",WHITE),
      ("2年ぶり","東洋大が選考で出場権",WHITE)],
     "男女3人ずつ・6区間20km　長居に新コース",
     "シード11校＋選考10校＋関西学連選抜　出典：月刊陸上競技（12/22）",
     "posts/mixed_ekiden_2027.png")
# 一橋大の色は未確認のため、学校色ではない灰色にする
card("#8A8F99","関東学生連合　箱根駅伝エントリー","一橋大から初の選出・有川紘樹",
     [("一橋大4年・元高校球児","都立武蔵高では野球部の主将",GOLD),
      ("箱根予選会の個人順位","1年469位 → 3年256位 → 4年79位",WHITE),
      ("自己記録","10000m 29分01秒75 ／ ハーフ 1時間2分58秒",WHITE)],
     "常連校の選手に区間順位で勝つのが目標",
     "第103回箱根駅伝は1/2・3　出典：月刊陸上競技（12/22）",
     "posts/arikawa_rengo.png")
