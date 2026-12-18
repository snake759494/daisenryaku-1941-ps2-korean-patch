"""대상 그림의 글자 상자를 다시 검출해 잘라 모은 표"""
import sys,json,os; sys.path.insert(0,'tools')
from det import *
B0=json.load(open('work/det/b0.json'))
K=[k for k in B0 if not any(x in k for x in('result','Title','new_game','icon0','icon1'))]
N={};x=y=0;W=1300;s=Image.new('RGB',(W,9000),(110,110,110));d=ImageDraw.Draw(s)
for k in K:
    i=Image.open('work/img/'+k+'.png').convert('RGBA');N[k]=detect(i)
    if not N[k]: continue
    t=k.replace('map_','').replace('system_','');
    if x+420>W: x=0;y+=30
    d.text((x,y+8),t,fill='yellow');x+=len(t)*6+6
    for n,(X,Y,w,h) in enumerate(N[k]):
        c=i.crop((X-5,Y-2,X+w+5,Y+h+2));
        if x+c.width+16>W: x=0;y+=30
        d.text((x,y+8),str(n),fill=(255,0,255) if n%2 else (0,255,255));s.paste(c,(x+14,y),c);x+=c.width+18
    x+=10
s=s.crop((0,0,W,y+30));s.save('work/c.png');json.dump(N,open('work/det/boxes2.json','w'));print(s.size,len(N))
for j in range(0,s.height,1300): s.crop((0,j,W,min(s.height,j+1300))).save('work/c%d.png'%(j//1300))
