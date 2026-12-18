"""그림 모음표: sheet.py 출력.png 최대폭 파일..."""
import sys
from PIL import Image,ImageDraw
o,W=sys.argv[1],int(sys.argv[2]); x=y=h=0; P=[]
for f in sys.argv[3:]:
    i=Image.open(f).convert('RGBA'); t=f.replace('\\','/').split('/')[-1][:-4]
    w=max(i.width,len(t)*6)+6
    if x+w>W: x=0;y+=h;h=0
    P.append((i,x,y,t)); x+=w; h=max(h,i.height+14)
s=Image.new('RGB',(W,y+h),(90,90,140)); d=ImageDraw.Draw(s)
for i,x,y,t in P: d.text((x,y),t,fill='yellow'); s.paste(i,(x,y+12),i)
s.save(o)
