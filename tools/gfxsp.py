"""모양이 특수한 그림: 지형 이름표, 기울인 도장, 시작 메뉴, 작전 결과, 타이틀 로고"""
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
S='SeoulHangangEB.ttf';G='NanumSquareNeo-dEb.ttf';HV='NanumSquareNeo-eHv.ttf'
def glyph(t,font,h,track=0,ss=4,sx=1,bold=0):
    """글자 높이 h(px) 로 그린 덮임값(ss 배 확대본)"""
    f=ImageFont.truetype(font,200);b=f.getbbox('한');f=ImageFont.truetype(font,round(200*h*ss/(b[3]-b[1])))
    W=int(sum(f.getlength(c)+track*ss for c in t))+20*ss;i=Image.new('L',(W,int(h*ss*2.2)));d=ImageDraw.Draw(i);x=8*ss
    for c in t: d.text((x,ss*4),c,font=f,fill=255,stroke_width=int(bold*ss));x+=f.getlength(c)+track*ss
    i=i.crop(i.getbbox())
    return i.resize((int(i.width*sx),i.height),Image.LANCZOS)
def canvas(a,g,cx,cy,ss=4,ang=0):
    H,W=a.shape[:2];c=Image.new('L',(W*ss,H*ss))
    if ang: g=g.rotate(ang,Image.BICUBIC,expand=True)
    c.paste(g,(int(cx*ss-g.width/2),int(cy*ss-g.height/2)));return np.asarray(c)
def down(m,ss=4): return cv2.resize(m.astype(np.float32)/255,None,fx=1/ss,fy=1/ss,interpolation=cv2.INTER_AREA)
def mix(a,m,col): a[...,:3]=a[...,:3]*(1-m[...,None])+np.array(col,float)*m[...,None]
SP={}
def chimei(t):
    def f(a):
        H,W=a.shape[:2];g=glyph(t,G,16);k=min(1,(W-6)*4/g.width);g=g.resize((int(g.width*k),g.height))
        m=down(canvas(a,g,W/2,H/2))[...,None];i=a[1:-1,1:-1];i[:]=[0,0,0,255*168/255*2 if 0 else i[...,3].min()]
        z=a[1:-1,1:-1];m=m[1:-1,1:-1];lo=z[0,0,3];z[:]=np.concatenate([207*m,207*m,207*m,lo+(BASE-lo)*m],2)
    return f
BASE=242.
def icon(t):
    def f(a):
        H,W=a.shape[:2];z=a[2:-2,2:-2];g=z[...,:3].mean(2);b=np.median(z[...,:3][g>np.quantile(g,.6)],0)
        z[...,:3]=b*np.linspace(1.06,.92,H-4)[:,None,None];m=down(canvas(a,glyph(t,S,19,bold=.4),W/2,H/2));mix(a,m,(24,24,24))
    return f
def load():
    for l in open('trans/img.txt',encoding='utf8'):
        if l[0]=='[': k=l.strip()[1:-1]
        elif l[:2]=='@=': SP[k]=chimei(l[2:].strip())
        elif l[:2]=='#=': SP[k]=icon(l[2:].strip())
load()
def dil(m,r): return cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))
def wide(t,h,w):
    """높이 h, 폭 w 로 자간을 벌린 글자"""
    g=glyph(t,HV,h);tr=max(0,(w-g.width/4)/(len(t)-1));return glyph(t,HV,h,track=tr)
def menu(lines,c):
    def f(a):
        a[:]=0;m=np.zeros((a.shape[0]*4,a.shape[1]*4),'u1')
        for t,y in lines: m=np.maximum(m,canvas(a,wide(t,19,{'뉴 게임':86,'로 드':48,'달성률':60}[t]),322.5,y))
        sh=np.roll(m,(6,6),(0,1));M=down(m);sh=down(sh);gl=cv2.GaussianBlur(down(dil(m,8)),(0,0),3)*.42
        A=np.maximum(np.maximum(M,sh),gl);a[...,3]=A*254
        a[...,:3]=(c*M/np.maximum(A,1e-6))[...,None]
    return f
for k,L,c in (('4_000_new_game01',[('뉴 게임',321),('로 드',353)],126),('5_000_new_game02',[('달성률',384.5)],126),('6_000_new_game03',[('뉴 게임',321)],229),('7_000_new_game04',[('로 드',353)],229),('8_000_new_game05',[('달성률',384.5)],229)): SP['system_opening.agp/'+k]=menu(L,c)
def result(t):
    def f(a):
        x0,y0,x1,y1=120,45,520,155;p=a[y0:y1,x0:x1,:3];m=(np.abs(p-230).max(2)<3).astype('u1')
        n,lb,sc,_=cv2.connectedComponentsWithStats(m);k=np.zeros_like(m)
        for i in range(1,n):
            X,Y,w,h,s=sc[i]
            if s>60 and Y>4 and Y+h<106 and X>6: k[lb==i]=1
        k=dil(k,7);sp=100-y0
        for q in (slice(0,sp),slice(sp,None)): p[q]=cv2.inpaint(p[q].clip(0,255).astype('u1').copy(),k[q],5,cv2.INPAINT_TELEA)
        a[y0:y1,x0:x1,:3]=p
        M=np.zeros((a.shape[0]*4,a.shape[1]*4),'u1')
        for c,cx in zip(t,(174,267,367,458)): M=np.maximum(M,canvas(a,glyph(c,S,71,bold=2,sx=1.12),cx+2,91))
        mix(a,cv2.GaussianBlur(down(dil(M,16)),(0,0),4)*.55,(0,0,0));mix(a,down(dil(M,9)),(8,8,8));mix(a,down(M),(229,229,229))
    return f
for i,n in enumerate('tank ship zero landing takeoff'.split()): SP['system_result.agp/%d_000_%s'%(i,n)]=result('작전성공')
SP['system_result.agp/5_000_fail']=result('작전실패')
def stamp(a):
    b=np.array(Image.open('work/img/system_aratio.agp/3_000_tassei_m01.png')).astype(float)
    P=np.array([(320,138),(408,115),(416,142),(328,164)],float);c=P.mean(0);Q=c+(P-c)*[.955,.955];u=(P[1]-P[0])/np.hypot(*(P[1]-P[0]));v=(P[3]-P[0])/np.hypot(*(P[3]-P[0]))
    L=np.hypot(*(P[1]-P[0]))/2-3.2;K=np.hypot(*(P[3]-P[0]))/2-3.2
    poly=np.array([c-u*L-v*K,c+u*L-v*K,c+u*L+v*K,c-u*L+v*K]);m=np.zeros(a.shape[:2],'u1');cv2.fillConvexPoly(m,np.round(poly).astype(int),1)
    a[...,:3][m>0]=b[...,:3][m>0]
    g=glyph('작전 실패',S,18,bold=.3);k=min(1,(2*L-5)*4/g.width);g=g.resize((int(g.width*k),g.height))
    t=down(canvas(a,g,*c,ang=np.degrees(np.arctan2(-u[1],u[0]))));mix(a,t*.92,(132,28,24))
SP['system_aratio.agp/4_000_tassei_m02']=stamp
def logosub(h=448,w=640,y=291,size=15.5):
    """원본 로고 아래에 얹는 작은 한글 자막 (글자 덮임, 테두리 덮임)"""
    M=canvas(np.zeros((h,w,4)),glyph('대전략 1941 ~역전의 태평양~',HV,size,track=.8),321,y);return down(M),down(dil(M,8))
def logo(a):
    """타이틀: 일본어 로고는 그대로 두고 아래 빈 곳에 자막처럼 한글만"""
    m,b=logosub();mix(a,b,(16,16,16));mix(a,m,(255,255,255))
SP['system_opening.agp/0_000_Title']=logo

# ── 설계도 설명(갈무리체), 수속 용지 손글씨, 초기 시작 화면, 더미 그림
K3=np.ones((3,3),'u1')
def lab(a,x,y,w,h,t,size,font='tools/font/Galmuri7.ttf',keep=None,ink=24,dark=None,left=False):
    """상자 안 글자를 지우고 같은 자리·같은 색으로 한글. 긴 선과 keep(덮은 물건)은 남김"""
    H,W=a.shape[:2];e=8;X0,Y0,X1,Y1=max(x-e,0),max(y-e,0),min(x+w+e,W),min(y+h+e,H);p=a[Y0:Y1,X0:X1,:3];g=p.mean(2).astype('u1')
    hat=cv2.morphologyEx(cv2.copyMakeBorder(g,8,8,8,8,cv2.BORDER_REFLECT),cv2.MORPH_BLACKHAT,np.ones((11,11),'u1'))[8:-8,8:-8]
    m=(hat>ink*.45).astype('u1');ln=cv2.morphologyEx((hat>ink*.45).astype('u1'),cv2.MORPH_OPEN,np.ones((1,max(13,min(70,int(w*.75)))),'u1'))
    z=np.zeros_like(m);z[y-Y0:y-Y0+h,x-X0:x-X0+w]=1;m=cv2.dilate(m,K3)&z;m[cv2.dilate(ln,np.ones((1,5),'u1'))>0]=0
    if keep is not None: m[keep[Y0:Y1,X0:X1]>0]=0
    b=m>0;ok=~b
    if keep is not None: ok&=keep[Y0:Y1,X0:X1]==0
    if b.any():
        col=np.percentile(p[b],dark or 12,axis=0);q=p.copy();v=(ok&(hat<ink*.4)).astype(float);n=d=0
        for sg,wt in ((2,1),(6,1e-2),(20,1e-4)): n=n+cv2.GaussianBlur(q*v[...,None],(0,0),sg)*wt;d=d+cv2.GaussianBlur(v,(0,0),sg)*wt
        f=n/np.maximum(d,1e-12)[...,None];r=(q-f)[v>0];r=r[np.abs(r).max(1)<9]
        if len(r): f=f+r[np.random.default_rng(5).integers(0,len(r),f.shape[:2])]*.6
        p[b]=f[b]
    else: col=np.array([90,80,60.])
    if not t.strip(): return
    px=font.endswith(('7.ttf','9.ttf'));f=ImageFont.truetype(font,size if px else size*4);k=1 if px else 4
    bb=f.getbbox(t);i=Image.new('L',(bb[2]-bb[0],bb[3]-bb[1]));d=ImageDraw.Draw(i)
    if px: d.fontmode='1'
    d.text((-bb[0],-bb[1]),t,font=f,fill=255)
    if k>1: i=i.resize((max(1,i.width//k),max(1,i.height//k)),Image.BOX)
    if i.width>w+16: i=i.resize((w+16,i.height),Image.LANCZOS)
    c=np.asarray(i)/255.;cx=x if left else int(round(x+(w-c.shape[1])/2))
    z=ln[y-Y0:y-Y0+h+4,x-X0:x-X0+w].sum(1);yy=np.where(z>w*.45)[0];base=y+(yy[yy>h//2][0]-1 if px and (yy>h//2).any() else h)
    cy=int(base-c.shape[0]) if px else int(round(y+(h-c.shape[0])/2)) if not left else y+1
    if cy<1: cy=1
    cx=max(0,min(cx,W-c.shape[1]));c=c[:H-cy]
    if keep is not None: c=c*(keep[cy:cy+c.shape[0],cx:cx+c.shape[1]]==0)
    r=a[cy:cy+c.shape[0],cx:cx+c.shape[1]];loc=np.median(r[...,:3].reshape(-1,3),0);col=np.minimum(col,loc*(.62 if left else .5))
    r[...,:3]=r[...,:3]*(1-c[...,None]*.92)+col*c[...,None]*.92
PL=[(132,12,53,9,'안테나 지주',8),(223,7,78,8,'99식 20mm 2호 고정기총',8),(335,5,48,8,'기화기 흡입구',8),(454,13,32,7,'프로펠러',8),(455,21,18,8,'중량',8),(513,27,22,8,'피토관',8),
    (84,71,14,8,'꼬리바퀴',8),(189,71,20,7,'플랩',8),(223,82,21,7,'주바퀴',8),(289,73,19,8,'배기관',8),(282,81,31,8,'오일 냉각기',8),(471,64,33,7,'주익 상반각',8)]
SH=[(190,4,32,7,'관제 안테나',8),(263,16,21,7,'후부 연돌',8),(164,40,21,7,'제2부포',8),(167,56,21,7,'제3주포',8),(102,63,17,7,'46cm포',8),(43,66,31,7,'관제 안테나',8),
    (335,8,22,7,'제1함교',8),(339,32,22,7,'제2함교',8),(367,56,21,7,'제1부포',8),(407,56,21,7,'제2주포',8),(463,64,21,7,'제1주포',8)]
TK=[(49,7,14,8,'기총',8),(159,23,64,8,'시소식 서스펜션',8),(245,6,25,8,'기총 x1',8),(407,6,45,8,'1식 47mm 전차포',8),(404,27,25,8,'기총 x1',8),(152,37,32,8,'97식 중전차',8)]
def plan(L,dy=0):
    def f(a):
        for x,y,w,h,t,s in L: lab(a,x,y+dy,w,h,t,s)
    return f
SP['system_briefing.agp/2_000_sien05']=plan(PL);SP['system_briefing.agp/3_000_sien06']=plan(SH);SP['system_briefing.agp/4_000_sien07']=plan(TK)
SP2={'system_briefing.agp/1_000_sien01':plan(SH,224)}
def engine(a):
    for x,y,w,h,t,s in ((30,12,63,13,'연소 개념도',13),(0,90,31,9,'흡기구',10),(55,90,27,10,'압축기',10),(104,92,27,10,'연소기',10),(150,91,30,9,'터빈',10),(188,85,21,9,'노즐',10)): lab(a,x,y,w,h,t,s,'SeoulHangangEB.ttf')
SP['system_briefing.agp/5_000_sien08']=engine
def paper(L):
    def f(a):
        z=a[...,:3].astype(float);k=((z[...,0]-z[...,1]>26)|(z.min(2)<50)|(z[...,0]-z[...,2]>62)).astype('u1')
        k=cv2.morphologyEx(k,cv2.MORPH_OPEN,K3);n,lb,sc,_=cv2.connectedComponentsWithStats(k);K=np.zeros_like(k)
        for i in range(1,n):
            if sc[i][4]>60: K[lb==i]=1
        K=cv2.morphologyEx(K,cv2.MORPH_CLOSE,np.ones((9,9),'u1'));K=cv2.dilate(K,np.ones((3,3),'u1'));K2=cv2.dilate(K,np.ones((5,5),'u1'))
        for i,ws in enumerate(L):
            y=[119,132,145,158,171,184][i];h=11 if i<5 else 8;e=K2.copy()
            lab(a,519,y,112,h if i<5 else 6,' ',10,'SeoulHangangM.ttf',e,ink=22,left=True)
            for x,t in ws: lab(a,x,y,118,h,t,10.5,'SeoulHangangM.ttf',K,ink=255,left=True)
    return f
SP['map_name.ag/_000_name01']=paper([[(520,'이하 부대의 명칭을')],[(520,'입력할 것을'),(607,'승인')],[(520,'함.')],[(520,'단, 명칭을'),(607,'고칠')],[(520,'경우에는 변경 절차를')],[(520,'밟을 것.')]])
SP['map_name.ag/_001_name02']=paper([[(594,'명칭을')],[(612,'승인')],[(520,'함.')],[(520,'단, 재차'),(598,'변경할')],[(520,'경우에는 같은 절차를')],[(520,'밟을 것.')]])
def dummy(i):
    def f(a):
        m=a[...,3]>120;col=np.median(a[m][:,:3],0);b=a[30:].copy();a[:30]=0
        g=down(canvas(a,glyph('더미',HV,22,track=3),45,16));a[:30,:,:3]=col;a[:30,:,3]=g[:30]*a[m if 0 else slice(None)][...,3].max() if 0 else g[:30]*255
    return f
for i in range(3): SP['battle_unit_133.agp/%d_000_'%i]=dummy(i)
def emb(t):
    def f(a):
        import gfx
        o=a.copy();H,W=a.shape[:2];M=np.zeros((H,W),'u1');M[4:H-4,20:W-20]=1;gfx.metal(a,M)
        g=wide(t,26,122 if len(t)>3 else 86) if len(t)<6 else glyph(t,HV,21);m=canvas(a,g,W/2,H/2)
        hi=down(np.roll(m,(6,6),(0,1)));lo=down(m)
        mix(a,hi*.8,(196,208,204));mix(a,lo*.85,(34,44,42))
    return f
for i,t in enumerate(('처음부터','이어하기','병기 열람','옵 션'),1): SP['system_title.agp/%d_000_'%i]=emb(t)
def title0(a):
    import gfx
    d=(a[...,:3].max(2)<70).astype('u1');M=np.zeros_like(d);M[55:170,120:422]=d[55:170,120:422];M=cv2.dilate(M,np.ones((5,7),'u1'))
    for y in np.where(M.any(1))[0]: a[y,M[y]>0,:3]=np.median(a[y,450:600,:3],0)     # 결을 줄여 원래 크기 안에
    g=glyph('대전략',HV,88);g=g.resize((290*4,g.height));mix(a,down(canvas(a,g,272,107)),(0,0,0))
SP['system_title.agp/0_000_']=title0
