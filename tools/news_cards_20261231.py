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


card("#1E4E9C","第103回箱根駅伝 エントリー選手の出身地","都道府県1位は千葉と兵庫",
     [("都道府県別（全21チーム336人）","千葉 23人／兵庫 23人",GOLD),
      ("3〜5位","愛知 17人・神奈川 16人・埼玉と福岡 15人",WHITE),
      ("市町村別の最多","京都市 7人（前回4人）",WHITE)],
     "山形は10人、前回4人から倍増以上",
     "月刊陸上競技のアンケート調べ（12/31掲載）",
     "posts/hakone_shusshinchi.png")

card("#C2386E","埼玉医科大グループ女子駅伝部","赤坂よもぎ監督が退任",
     [("退任","2026年12月31日付",GOLD),
      ("名城大時代","4年時に主将、全日本大学女子駅伝で初優勝",WHITE),
      ("後任","顧問の輿水勝美さん",WHITE)],
     "2025年4月から監督を務めた",
     "12/31 チーム発表（月刊陸上競技の報道より）",
     "posts/akasaka_tainin.png")
