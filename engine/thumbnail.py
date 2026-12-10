import json,pathlib
from PIL import Image,ImageDraw,ImageFont
R=pathlib.Path(__file__).resolve().parents[1];d=json.loads((R/"projects/moon_recession/project.json").read_text());im=Image.new("RGB",(1280,720),(3,7,17));p=ImageDraw.Draw(im)
for i in range(220):
 x=i*173%1280;y=i*293%720;p.ellipse((x,y,x+3,y+3),fill=(70,105,145))
p.ellipse((35,120,620,705),fill=(13,72,142),outline=(50,190,255),width=9);p.ellipse((690,180,1030,520),fill=(132,132,128),outline=(220,220,210),width=6);p.arc((90,80,1120,680),190,350,fill=(40,190,255),width=10)
fp="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf";f=ImageFont.truetype(fp,82);g=ImageFont.truetype(fp,112)
p.rounded_rectangle((650,35,1235,155),radius=24,fill=(5,14,28),outline=(45,190,255),width=4);p.text((680,48),"THE MOON IS",font=f,fill="white",stroke_width=3,stroke_fill="black");p.rounded_rectangle((650,535,1235,680),radius=24,fill=(255,205,50));p.text((680,545),d["thumbnail_text"],font=g,fill=(5,9,20),stroke_width=2,stroke_fill="white")
(R/"out").mkdir(exist_ok=True);im.save(R/"out/thumbnail.png");print("Thumbnail generated")
