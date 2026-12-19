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

# 襷の色は大学のものではなく、男女で分けた色
card("#CF0100","12/20 都大路・男子 12:30スタート","中大合格の吉田星が1区へ",
     [("吉田星（東海大札幌③）","5000m 13分34秒92（高校歴代11位）",GOLD),
      ("1区での目標","28分35秒・区間賞",WHITE),
      ("ほかの中大合格者","赤坂直人（佐久長聖③）・大沼光琉（豊川③）・久保和寛（九州学院③）",WHITE)],
     "未来の箱根ランナーを探すなら、まず1区",
     "丸数字は学年。第77回全国高校駅伝　出典：月刊陸上競技",
     "posts/miyakooji_danshi.png")
card("#C2386E","12/20 都大路・女子 10:20スタート","長野東の3連覇か、仙台育英か",
     [("長野東　1区は川上南海③","前回の1区で区間賞（19分06秒）",WHITE),
      ("仙台育英　2区は長森結愛②","5000m 15分17秒71の高校記録",GOLD),
      ("前回の優勝と今年の宮城県予選","長野東 1時間6分30秒 ／ 仙台育英 1時間6分42秒",WHITE)],
     "序盤の1区・2区から目が離せない",
     "丸数字は学年。第38回全国高校駅伝　出典：月刊陸上競技",
     "posts/miyakooji_joshi.png")
