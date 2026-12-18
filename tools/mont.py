"""mont.py 출력 폭 배율 그림…"""
import sys
from PIL import Image
o,W,S=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]);x=y=h=0;P=[]
for f in sys.argv[4:]:
    i=Image.open(f).convert('RGBA');i=i.resize((int(i.width*S),int(i.height*S)),Image.NEAREST if S==int(S) else Image.BOX)
    if x+i.width>W:x=0;y+=h;h=0
    P.append((i,x,y));x+=i.width+6;h=max(h,i.height+6)
s=Image.new('RGB',(W,y+h),(110,110,110))
for i,x,y in P:s.paste(i,(x,y),i)
s.save(o);print(s.size)
