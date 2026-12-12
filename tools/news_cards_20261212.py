import sys
sys.path.insert(0,'src')
from PIL import Image, ImageDraw
from image import font, fit, hex2rgb, NAVY, WHITE, GOLD, GRAY, W, H

img = Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
d.polygon([(W-392,0),(W-216,0),(W,288),(W,512)],fill=WHITE)
d.polygon([(W-380,0),(W-250,0),(W,330),(W,500)],fill=hex2rgb("#862633"))
d.polygon([(W-250,0),(W-228,0),(W,300),(W,330)],fill=hex2rgb("#FFFFFF"))
f=font("bold",30); d.text((W-60-d.textlength("#襷ログ",font=f),H-70),"#襷ログ",font=f,fill=GRAY)

d.text((60,50),"3冠を狙う早稲田大",font=font("bold",40),fill=GOLD)
d.text((60,100),"10000m平均は最下位の謎",font=font("black",62),fill=WHITE)
d.line([(60,195),(780,195)],fill=GRAY,width=2)
rows=[("10000m平均","29分05秒60（21チーム中21位）",WHITE),
      ("今季の駅伝","出雲・全日本ともに優勝",GOLD),
      ("1万mの記録なし","増子陽太①・新妻遼己①・本田桜二郎①",WHITE)]
for i,(k,v,c) in enumerate(rows):
    y=220+i*95
    d.text((60,y),k,font=font("bold",30),fill=GRAY)
    d.text((60,y+38),v,font=fit(d,v,"black",42,1000),fill=c)
d.text((60,H-100),"記録が出ていない1年生3人が平均に入っていない",font=font("bold",26),fill=GRAY)
d.text((60,H-55),"丸数字は学年。第103回箱根駅伝 2027.1.2-3",font=font("bold",22),fill=GRAY)
img.save("posts/waseda_heikin.png")
