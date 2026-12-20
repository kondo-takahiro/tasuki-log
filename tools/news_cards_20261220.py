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

card("#862633","早稲田大 来春の入部予定者（長距離）","5000m13分台が4人",
     [("米永侑悟（鹿児島工）","13分39秒台・インターハイ3位",GOLD),
      ("藤井雄大（宮崎日大）／ 梅田大陸（須磨学園）","13分47秒07 ／ 13分51秒62",WHITE),
      ("宮川大樹（八千代松陰）","13分58秒77・都大路3区で区間8位",WHITE)],
     "藤井と梅田は、今日の都大路で1区を走った",
     "12/20発表。長距離・駅伝男子は全7人。記録は5000m　出典：月刊陸上競技ほか",
     "posts/waseda_shinnyusei.png")
# 大会の色ではなく、女子の大会に使ってきた色
card("#C2386E","12/20 山陽女子ロード（岡山）","西村美月が日本人トップ",
     [("ハーフ 3位　西村美月（天満屋グループ）","1時間9分45秒・自己新",GOLD),
      ("ハーフ 優勝　M.アキドル（コモディイイダ）","1時間8分05秒・大会5連覇",WHITE),
      ("10km 日本人トップの2位　佐々木梨七（積水化学）","32分04秒",WHITE)],
     "冷たい雨の中、自己ベストを4秒更新",
     "第45回山陽女子ロードレース大会　出典：月刊陸上競技",
     "posts/sanyo_joshi.png")
