"""그림 속 글자 상자 자동 검출 → 번호 표시. det.py 출력 폭 배율 파일…  (상자는 work/det/boxes.json 에 저장)"""
import sys,os,json,cv2,numpy as np
from PIL import Image,ImageDraw
J='work/det/boxes.json';B=json.load(open(J)) if os.path.exists(J) else {}
def detect(im):
    a=np.array(im.convert('RGBA')).astype(float);al=a[...,3:]/255
    g=cv2.cvtColor((a[...,:3]*al+110*(1-al)).astype('u1'),cv2.COLOR_RGB2GRAY)
    H,W=g.shape;out=[]
    for m in ((cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,np.ones((13,13),'u1'))>45),(cv2.morphologyEx(g,cv2.MORPH_TOPHAT,np.ones((13,13),'u1'))>45)):
        m=m.astype('u1')
        for k in ((1,20),(18,1)):
            if W>=k[1] and H>=k[0]: m&=~cv2.dilate(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones(k,'u1')),np.ones((3,3),'u1'))&1
        n,l,s,c=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((3,11),'u1')))
        for x,y,w,h,ar in s[1:]:
            x+=5;w-=10;y+=1;h-=2
            if h<9 or h>24 or w<9: continue
            f=m[y:y+h,x:x+w].mean()
            if f<.12: continue
            if any(x<X+Z and X<x+w and y<Y+V and Y<y+h for X,Y,Z,V in out): continue
            out.append([int(v) for v in (x,y,w,h)])
    return sorted(out,key=lambda b:(b[1]//8,b[0]))
if __name__=='__main__':
    o,W,S=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);x=y=h=0;P=[]
    for f in sys.argv[4:]:
        i=Image.open(f).convert('RGBA');k='/'.join(f.replace('\\','/').split('/')[-2:]);k=k[:-4];b=B[k]=detect(i)
        i=i.resize((i.width*S,i.height*S));w=max(i.width,len(k)*6)+8
        if x+w>W:x=0;y+=h;h=0
        P.append((i,b,x,y,k));x+=w;h=max(h,i.height+16)
    s=Image.new('RGB',(W,y+h),(110,110,110));d=ImageDraw.Draw(s)
    for i,b,x,y,k in P:
        d.text((x,y),k.replace('map_',''),fill='yellow');s.paste(i,(x,y+12),i)
        for n,(X,Y,w,h) in enumerate(b):
            d.rectangle((x+X*S-2,y+12+Y*S-2,x+(X+w)*S+1,y+12+(Y+h)*S+1),outline='red');d.text((x+X*S-12,y+10+Y*S-6),str(n),fill=(255,0,255))
    s.save(o);json.dump(B,open(J,'w'))
