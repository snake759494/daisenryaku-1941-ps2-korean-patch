"""크레딧 동영상: 원본을 가리지 않고 직책 오른쪽과 로고 아래에 작은 한글을 얹음"""
import numpy as np,cv2
import gfxsp as g
from movie import W,H
from movop import rgb,setbox
# (기준 프레임, 줄 가운데 y, 일본어 오른쪽 끝 x, 한글)
L=[(420,257,527,'총괄 프로듀서'),(420,330,400,'프로듀서'),(700,139,382,'디렉터'),(700,193,368,'기획'),(700,265,450,'메인 프로그래머'),(700,319,367,'프로그램'),
 (980,166,465,'아트 디렉션'),(980,219,382,'그래픽'),(980,345,485,'무비 디렉션'),(1260,155,482,'사운드 프로듀서'),(1260,209,384,'작곡'),(1260,263,450,'사운드 디자이너'),(1260,317,315,'판매'),
 (1540,217,320,'홍보'),(1540,290,447,'패키지 일러스트'),(1540,344,546,'패키지·설명서'),(1820,171,345,'제작 협력'),(2070,None,0,'테스트 플레이')]
def run(F,test=None):
    D=lambda k:(F[k,:H,275:470]<60).astype(np.float32)
    sh=[]
    for k in range(430,2100,150):
        b=D(k+200);a=D(k)[260:350];_,v,_,p=cv2.minMaxLoc(cv2.matchTemplate(b,a,cv2.TM_CCOEFF_NORMED));sh.append(((260-p[1])/200,v))
    v=float(np.median([a for a,b in sh]));print('스크롤',v,[(round(a,3),round(b,2)) for a,b in sh])
    if test: return v
    G=[]
    for k0,y,x,t in L:
        if y is None: k0,y,x=TP
        im=g.glyph(t,g.G,13.5,track=.3);im=im.resize((min(im.width,(W-x-9-10)*4),im.height),3)
        G.append((y+v*k0,x+9,np.asarray(im).astype(np.float32)/255))
    lm,lb=[q for q in g.logosub(size=12.5,y=383)];d=155-321
    lm=np.roll(lm,d,1);lb=np.roll(lb,d,1);R=rgb(F[700]).astype(float)[315:375,40:270]
    ref=np.abs(R-np.median(R))>0
    m0=(R.min(2)>245)|(R.max(2)<40)|(R[...,0]-R[...,1]>120)
    al=[float(np.clip(((np.abs(rgb(F[k])[315:375,40:270].astype(float)-R).max(2)[m0]<60).mean()-.45)/.4,0,1)) for k in range(len(F))]
    al=np.convolve(np.pad(al,4,'edge'),np.ones(9)/9,'valid');print('로고',np.round(al[::60],2))
    for k in range(len(F)):
        M=np.zeros((H,W),np.float32)
        for Y,x,c in G:
            y=Y-v*k;a=min(np.clip((y-60)/22,0,1),np.clip((388-y)/22,0,1))
            if a<=0 or k<200: continue
            h,w=c.shape;A=np.float32([[.25,0,x],[0,.25,y-h/8]]);w=cv2.warpAffine(cv2.GaussianBlur(c,(0,0),1.6),A,(W,H),flags=cv2.INTER_LINEAR);M=np.maximum(M,w*a)
        b=lb*al[k]
        if M.max()<.03 and al[k]<.03: continue
        n=rgb(F[k]).astype(float);s=np.maximum(cv2.GaussianBlur(M,(0,0),1.3)*.6,0)[...,None];n=n*(1-s)+235*s
        n=n*(1-M[...,None])+np.array([24,24,40])*M[...,None];n=n*(1-b[...,None])+16*b[...,None];z=(lm*al[k])[...,None];n=n*(1-z)+250*z
        if al[k]>=.03: ys,xs=np.where(lb>.01);setbox(F,k,n,xs.min()-2,ys.min()-2,xs.max()+3,min(H,ys.max()+3))
        if M.max()>=.03:
            ys,xs=np.where(cv2.dilate(M,np.ones((9,9),'u1'))>.02)
            # 줄마다 따로 기록
            for y0 in np.split(np.unique(ys),np.where(np.diff(np.unique(ys))>1)[0]+1):
                q=(ys>=y0[0])&(ys<=y0[-1]);setbox(F,k,n,xs[q].min(),y0[0],min(W,xs[q].max()+1),min(H,y0[-1]+1))
    return [60,100,150,200,300,420,560,700,980,1260,1540,1820,2070,2200,2340,2370,2400,2500]
TP=(2070,260,383)
