"""4bpp 스위즐 그림 풀어서 보기 → work/sw4/"""
import sys,os,glob;sys.path.insert(0,'tools')
import ag,numpy as np
from PIL import Image
B32=[[0,1,4,5,16,17,20,21],[2,3,6,7,18,19,22,23],[8,9,12,13,24,25,28,29],[10,11,14,15,26,27,30,31]]
B4=[[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]]
E0=[0,8,32,40,64,72,96,104];E1=[64,72,96,104,0,8,32,40]
def row(y):
    c=y//4;r=y%4;h=E1 if (r>=2)^(c&1) else E0
    return [256*0+128*c+v+2*k+16*(r&1)+(r>=2) for k in range(4) for v in h]
C4=np.array([row(y) for y in range(16)])
def uns(p,w,h):
    """CT32(w/2 x h/4) 로 올린 4bpp → 선형"""
    W=w//2;H=h//4;pw=max(1,-(-W//64));m=np.zeros(pw*max(1,-(-H//32))*16384,p.dtype)
    y,x=np.mgrid[0:H,0:W];X=x%64;Y=y%32
    blk=((y//32)*pw+x//64)*32+np.array(B32)[Y//8,X//8]
    wd=(np.where(y%2,2,0)+(x%8)//2*4+(x%2))+16*((y%8)//2)
    ad=(blk*64+wd)*8
    for k in range(8): m[ad+k]=p[((y*W+x)*8+k)]
    y,x=np.mgrid[0:h,0:w];pg=(y//128)*pw+x//128;bl=pg*32+np.array(B4)[(y%128)//16,(x%128)//32]
    return m[bl*512+C4[y%16,x%32]]
os.makedirs('work/sw4',exist_ok=True);n=0;L=[]
U=set(open('work/un.txt').read().split('\n'))
for q in sorted(U):
    f='work/fs/graphic/'+q.split('/')[0].replace('_','/',1)
    if not os.path.exists(f): f='work/fs/graphic/'+q.split('/')[0].replace('_','/')
    if not os.path.exists(f):
        f='work/fs/graphic/'+q.split('/')[0].replace('_','/',2)
    if not os.path.exists(f): print('?',q);continue
    d=open(f,'rb').read();c,j,_=q.split('/')[1].split('_',2)
    x=d if c=='' else ag.agp(d)[2][int(c)][1];r=ag.recs(x)[int(j)]
    if r[1]!=4 or not ag.flag(x,r)&0x80000000: continue
    b=np.frombuffer(ag.pix(x,r),np.uint8);p=np.stack([b&15,b>>4],1).ravel();w,h=r[2],r[3]
    k=ag.clut(x,r);im=k[uns(np.concatenate([p,np.zeros(w*h,p.dtype)])[:w*h],w,h)].astype('u1');im[...,3]=np.minimum(im[...,3].astype(int)*2,255)
    o='work/sw4/%04d_%s'%(n,q.split('/')[0][:20]+'_'+c+'.png');Image.fromarray(im,'RGBA').save(o);L.append(o);n+=1
open('work/l4.txt','w').write('\n'.join(L));print(n)
