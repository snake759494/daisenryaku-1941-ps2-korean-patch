"""오프닝 동영상: 연도·태평양 전쟁 발발·로고·자막"""
import numpy as np,cv2
from PIL import Image
import gfxsp as g
from movie import ink,W,H
def rgb(f): return cv2.cvtColor(f,cv2.COLOR_YUV2RGB_I420)
def yuv(x): return cv2.cvtColor(np.clip(x,0,255).round().astype('u1'),cv2.COLOR_RGB2YUV_I420)
def setbox(F,k,new,x0,y0,x1,y1):
    """new(rgb)의 상자 부분만 F[k]에 기록"""
    x0&=~1;y0&=~1;x1=(x1+1)&~1;y1=(y1+1)&~1;n=yuv(new);o=F[k]
    o[y0:y1,x0:x1]=n[y0:y1,x0:x1]
    q=H*W//4
    for p in (0,1):
        a=o[H:].reshape(-1)[p*q:(p+1)*q].reshape(H//2,W//2);b=n[H:].reshape(-1)[p*q:(p+1)*q].reshape(H//2,W//2)
        a[y0//2:y1//2,x0//2:x1//2]=b[y0//2:y1//2,x0//2:x1//2]
def titles():
    """(원본 로고 그림, 한글 M 흰 글자, B 테두리, 한글 부제 마스크)  타이틀 그림 좌표"""
    o=np.array(Image.open('work/img/system_opening.agp/0_000_Title.png').convert('RGB')).astype(float);k=np.array(Image.open('work/kimg/system_opening.agp/0_000_Title.png').convert('RGB')).astype(float)
    return o,k
def cap(F,f0,f1,ref,lines,size=21,sp=2,slide=None):
    mn=F[ref[0]:ref[1]:2,:H].min(0);th=cv2.morphologyEx(mn,cv2.MORPH_TOPHAT,np.ones((11,11),'u1'))
    L=[]
    for y0,y1,t in lines:
        M=np.zeros((H,W),'u1');M[y0-3:y1+3]=(th[y0-3:y1+3]>45)&(mn[y0-3:y1+3]>130);xs=np.where(M.sum(0)>0)[0];cx=(xs[0]+xs[-1])/2
        D=np.maximum(cv2.dilate(M,np.ones((7,7),'u1')),np.roll(cv2.dilate(M,np.ones((9,9),'u1')),(2,2),(0,1)));R=(D>0)&(cv2.dilate(M,np.ones((3,3),'u1'))==0)
        c=M>0;con=lambda y:np.median(y[c].astype(float))-np.median(y[R]);rc=np.median([con(F[k,:H]) for k in range(*ref)])
        al=np.array([1. if np.median(F[k,:H][c])>215 else np.clip(con(F[k,:H])/rc,0,1) for k in range(f0,f1)]);al[ref[0]-f0:ref[1]-f0]=1
        al=np.array([np.median(al[max(0,i-1):i+2]) for i in range(len(al))])
        i=ref[0]-f0
        al[:i]=np.maximum.accumulate(al[:i]) ;al[ref[1]-f0:]=np.minimum.accumulate(al[ref[1]-f0:])
        print(t,'x',xs[0],xs[-1],np.round(al[::6],2))
        K=ink(t,size,sp);kh,kw=K.shape;G=np.zeros((H,W));ky=int(round((y0+y1)/2-kh/2));kx=int(round(cx-kw/2));G[ky:ky+kh,kx:kx+kw]=K
        S=np.clip(cv2.GaussianBlur(G,(0,0),1.6)*1.7,0,.8)
        L.append((D,G,S))
        for j,a in enumerate(al):
            if a<.04 and not(j>=ref[1]-f0 and al[max(j-3,0)]>=.04) or slide and f0+j<slide[0]: continue   # 사라진 직후 3장은 흔적만 지움
            y=F[f0+j,:H];z=cv2.inpaint(y[y0-20:y1+20].copy(),D[y0-20:y1+20],4,cv2.INPAINT_TELEA).astype(float)
            s=S[y0-20:y1+20]*a;i_=G[y0-20:y1+20]*a;z=z*(1-s)+16*s;z=z*(1-i_)+235*i_;y[y0-20:y1+20]=np.clip(z,0,255).round()
    if slide:                                             # 두 줄이 벌어지며 나타나는 구간
        e,st,v=slide
        for k in range(st,e):
            a=(k-st)/(e-st);mv=lambda x,o:cv2.warpAffine(x.astype(np.float32),np.float32([[1,0,0],[0,1,o*(e-k)]]),(W,H))
            D=np.max([mv(d,o) for (d,_,_),o in zip(L,v)],0)>.3;y=F[k,:H];z=cv2.inpaint(y[160:290].copy(),D[160:290].astype('u1'),4,cv2.INPAINT_TELEA).astype(float)
            for (_,G,S),o in zip(L,v):
                s=mv(S,o)[160:290]*a;g_=mv(G,o)[160:290]*a;z=z*(1-s)+16*s;z=z*(1-g_)+235*g_
            y[160:290]=np.clip(z,0,255).round()
def flash(F,f0,f1,ref,crop,draw,w0,w1,fade,x=None):
    """줄어드는 큰 흰 글자. ref 프레임에서 모양을 얻고 폭을 (프레임,폭) 두 점으로 선형 보간"""
    R=rgb(F[ref]);y=F[ref,:H];M=np.zeros((H,W),'u1');a,b,c,d=crop;M[b:d,a:c]=(y[b:d,a:c]>213)&(R[b:d,a:c].min(2)>205)
    M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),'u1'));D=cv2.dilate(M,np.ones((9,9),'u1'))
    wd=lambda k:w0[1]+(w1[1]-w0[1])*(k-w0[0])/(w1[0]-w0[0])
    for k in range(f0,f1):
        s=wd(k)/wd(ref);A=np.array([[s,0,320.5*(1-s)],[0,s,222.5*(1-s)]]);m=(cv2.warpAffine(D*255,A,(W,H))>100).astype('u1')
        al=float(np.clip((fade[1]-k)/(fade[1]-fade[0]),0,1))
        if al<=0: break
        o=rgb(F[k]);n=cv2.inpaint(o,m,5,cv2.INPAINT_TELEA).astype(float);T=cv2.warpAffine(draw.astype(np.float32),A,(W,H))
        sh=np.clip(cv2.GaussianBlur(T,(0,0),1.5)*1.6,0,1)[...,None]*.75*al;n=n*(1-sh)+np.array([120,30,35])*sh;t=T[...,None]*al;n=n*(1-t)+252*t
        setbox(F,k,n,a-20,b-12,c+20,d+12)
def text(t,h,w,cx,cy,font='NanumSquareNeo-eHv.ttf'):
    G=g.glyph(t,font,h);G=G.resize((int(w*4),G.height));return g.down(g.canvas(np.zeros((H,W,4)),G,cx,cy))
def run(F):
    # 로고: 원본 그대로 두고 아래에 작은 한글 자막
    T=np.array(Image.open('work/img/system_opening.agp/0_000_Title.png').convert('RGB'))
    sf=cv2.SIFT_create(4000);bx=np.zeros(T.shape[:2],'u1');bx[155:290,90:590]=255
    kt,dt=sf.detectAndCompute(cv2.cvtColor(T,cv2.COLOR_RGB2GRAY),bx)
    def fit(k):
        q=rgb(F[k]);kq,dq=sf.detectAndCompute(cv2.cvtColor(q,cv2.COLOR_RGB2GRAY),None)
        m=[a for a,b in cv2.BFMatcher().knnMatch(dt,dq,2) if a.distance<.75*b.distance]
        A,i=cv2.estimateAffinePartial2D(np.float32([kt[x.queryIdx].pt for x in m]),np.float32([kq[x.trainIdx].pt for x in m]),ransacReprojThreshold=2);return A,int(i.sum())
    KM,KB=g.logosub(y=295,size=17)
    def add(k,A,al):
        if al<.03: return
        m,b=[cv2.warpAffine(x.astype(np.float32),A,(W,H),flags=cv2.INTER_AREA) for x in (KM,KB)];sh=np.maximum(cv2.GaussianBlur(b,(0,0),2)*.45,b)*al;m=m*al
        n=rgb(F[k]).astype(float);n=n*(1-sh[...,None])+16*sh[...,None];n=n*(1-m[...,None])+250*m[...,None]
        ys,xs=np.where(sh>.01);setbox(F,k,n,max(xs.min()-2,0),max(ys.min()-2,0),min(xs.max()+3,W),min(ys.max()+3,H))
    A1,n=fit(1720);print('로고 맞춤',A1.round(3).tolist(),n);y2=int(A1[1,1]*250+A1[1,2])
    low=np.zeros((H,W),bool);low[y2+4:y2+32,205:436]=1;sb=(rgb(F[1720]).max(2)<60)&low
    aS=[float(np.clip((235-np.median(F[k,:H][sb].astype(float)))/219,0,1)) if k>1604 else 0. for k in range(1545,len(F))];print('부제 농도',np.round(aS[::5],2))
    for k in range(1545,len(F)): add(k,A1,aS[k-1545])
    A2,n=fit(478);fr={k:fit(k) for k in (380,400,420,440,455)};ks=sorted(fr);P=np.array([fr[k][0].ravel() for k in ks]);print({k:v[1] for k,v in fr.items()})
    J=rgb(F[478]).astype(float);z=cv2.warpAffine((np.abs(T.astype(int)-235).max(2)>60).astype('u1')*(bx>0),A2,(W,H),flags=cv2.INTER_NEAREST)>0;v=[]
    for k in range(461,540): v.append(float(np.clip(((np.abs(rgb(F[k])-J).max(2)[z]<70).mean()-.35)/.5,0,1)))
    print('첫 로고 사라짐',np.round(v[::3],2))
    for k in range(374,540):
        if k<=460: add(k,np.array([np.interp(k,ks,P[:,i]) for i in range(6)]).reshape(2,3),min(1,(k-373)/10))
        else: add(k,A2,1. if k<487 else min(v[26:k-460]))
    # 3) 연도·발발
    flash(F,120,206,124,(350,195,412,250),text('년',36,37,379,222.5),(124,161),(178,143),(184,206))
    flash(F,239,340,250,(140,192,500,250),text('태평양 전쟁 발발',41,322,320.5,222.5),(242,341),(296,299),(303,338))
    # 4) 자막
    cap(F,560,667,(596,612),[(197,216,'사상 최대의 해전,'),(233,252,'그 포문이 열렸다')],slide=(590,553,(.607,-.55)))
    cap(F,1105,1230,(1142,1152),[(214,234,'지금, 역사는 다시 쓰이려 하고 있다')])
    return [116,124,180,196,242,296,315,330,376,400,440,470,480,495,505,512,558,566,574,582,588,600,640,1150,1170,1195,1586,1589,1592,1600,1620,1720]
