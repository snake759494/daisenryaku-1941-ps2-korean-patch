"""그림 벽: wall.py 접두어 폭 최대크기 < 목록  → work/wall_접두어NN.png (배경 분홍빛 회색)"""
import sys
from PIL import Image,ImageDraw
pre,W,mx=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);L=[l.strip() for l in sys.stdin if l.strip()]
H=1150;pg=0;x=y=m=0
def new(): return Image.new('RGB',(W,H),(120,90,110))
s=new();d=ImageDraw.Draw(s)
def out():
    global pg;s.save('work/wall_%s%02d.png'%(pre,pg));pg+=1
for n,q in enumerate(L):
    i=Image.open(q).convert('RGBA');k=min(1,mx/max(i.size))
    if k<1:i=i.resize((max(1,int(i.width*k)),max(1,int(i.height*k))),Image.LANCZOS)
    w=max(i.width,64)
    if x+w>W:x=0;y+=m;m=0
    if y+i.height+11>H: out();s=new();d=ImageDraw.Draw(s);x=y=m=0
    s.paste(i,(x,y+10),i);d.text((x,y),str(n)+' '+q.split('/')[-1][:max(6,w//6-4)],fill=(255,255,0));x+=w+3;m=max(m,i.height+13)
out();print(pg,len(L))
