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


# 学連チームに学校色はないため、学校色ではない灰色にする
# 大会に学校色はないため、どの学校とも重ならない色にする
card("#B03A5B","第46回大阪国際女子マラソン（1/31）","招待選手11人を発表",
     [("日本記録保持者","前田穂南（天満屋）2時間18分59秒",GOLD),
      ("前回の初マラソン日本最高","矢田みくに（エディオン）2時間19分57秒",WHITE),
      ("ペースメーカー","田中希実（豊田自動織機）・山本有真（積水化学）",WHITE)],
     "ロス五輪ファストパスは2時間16分59秒以内",
     "出典：TBS NEWS DIG・スポーツ報知・日刊スポーツ・産経新聞（12/24）",
     "posts/osaka_joshi_shotai.png")
