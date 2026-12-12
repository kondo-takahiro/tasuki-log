import sys
sys.path.insert(0,'src')
from PIL import Image, ImageDraw
from image import font, fit, hex2rgb, NAVY, WHITE, GOLD, GRAY, W, H

img = Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(img)
d.polygon([(W-392,0),(W-216,0),(W,288),(W,512)],fill=WHITE)
d.polygon([(W-380,0),(W-250,0),(W,330),(W,500)],fill=hex2rgb("#C2386E"))
d.polygon([(W-250,0),(W-228,0),(W,300),(W,330)],fill=hex2rgb("#1A1A1A"))
f=font("bold",30); d.text((W-60-d.textlength("#襷ログ",font=f),H-70),"#襷ログ",font=f,fill=GRAY)

d.text((60,50),"初優勝を狙う國學院大",font=font("bold",40),fill=GOLD)
d.text((60,100),"壮行会で希望区間を表明",font=font("black",62),fill=WHITE)
d.line([(60,195),(780,195)],fill=GRAY,width=2)
rows=[("6区","野中恒亨④（主将）",WHITE,"2年1区6位・3年3区3位"),
      ("2区","飯国新太",WHITE,""),
      ("5区","高石樹②",WHITE,"前回5区4位")]
for i,(k,v,c,n) in enumerate(rows):
    y=225+i*95
    d.text((60,y+4),k,font=font("black",54),fill=GOLD)
    d.text((200,y+8),v,font=fit(d,v,"black",46,700),fill=c)
    if n: d.text((200,y+66),n,font=font("bold",24),fill=GRAY)
d.text((60,H-108),"今季は出雲・全日本ともに2位",font=font("black",34),fill=GOLD)
d.text((60,H-55),"丸数字は学年。第103回箱根駅伝 2027.1.2-3",font=font("bold",22),fill=GRAY)
img.save("posts/kokugakuin_kibou.png")
