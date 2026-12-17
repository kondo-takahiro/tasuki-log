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

card("#00A95F","青学大が壮行会（12/17）","4連覇へ、原監督ラストの箱根",
     [("今季","出雲11位・全日本4位",WHITE),
      ("学内トライアル（12/13）","5000mで13分台が8人",GOLD),
      ("総合優勝","通算9度",WHITE)],
     "「羽ばたけ大作戦」でジャンプアップを",
     "第103回箱根駅伝 2027.1.2-3",
     "posts/aogaku_soukoukai.png")

card("#CF0100","中央大が会見（12/17）","目標は3位以上、優勝も狙う",
     [("今季","出雲5位・全日本5位",WHITE),
      ("節目","今回で100度目の出場（優勝14回）",GOLD),
      ("3区","本間颯が3年連続の区間賞を狙う",WHITE)],
     "山を30秒差以内でしのげば勝ち筋あり（藤原監督）",
     "第103回箱根駅伝 2027.1.2-3",
     "posts/chuo_kaiken.png")
