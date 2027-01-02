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



card("#CF0100","1/2 第103回箱根駅伝 往路 3区","本間颯、3区で3年連続区間賞",
     [("区間賞（中大・4年）","1時間1分43秒",GOLD),
      ("3区の3年連続区間賞","史上初",WHITE),
      ("中大の往路","2位　トップ早大と1分15秒差",WHITE)],
     "首位でタスキをつないだ3区のスペシャリスト",
     "日刊スポーツ・スポニチ・月刊陸上競技の報道より（2027/1/2）",
     "posts/honma_3ku_3renzoku.png")

card("#862633","1/2 第103回箱根駅伝 往路 5区","工藤慎作、1分26秒差を逆転",
     [("5区の山上り","早大・工藤慎作（4年）は4年連続",WHITE),
      ("タスキを受けた時点","首位の中大と1分26秒差",WHITE),
      ("早大の往路","19年ぶり14度目の優勝",GOLD)],
     "出雲・全日本に続く三冠まで、あと復路",
     "日刊スポーツ・月刊陸上競技の報道より（2027/1/2）",
     "posts/kudo_5ku_gyakuten.png")

card("#00A95F","1/2 第103回箱根駅伝 往路","青学大は往路5位",
     [("首位・早大との差","2分39秒",GOLD),
      ("原晋監督","今大会で退任。最後の箱根",WHITE),
      ("あすの6区（山下り）","前回区間3位の石川浩輝を投入へ",WHITE)],
     "逆転で総合4連覇なるか。勝負はあすの復路",
     "デイリースポーツ・日テレNEWSの報道より（2027/1/2）",
     "posts/aogaku_ouro_5i.png")
