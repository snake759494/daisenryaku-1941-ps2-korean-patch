"""그림 속 글자 → 한글.  files() = {PTFS 경로: 바이트}   지정표 trans/img.txt"""
import sys,os,struct,json; sys.path.insert(0,'tools')
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import ag
G='NanumSquareNeo-dEb.ttf';S='SeoulHangangEB.ttf';HV='NanumSquareNeo-eHv.ttf'
BX=json.load(open('trans/boxes.json'))
ALIAS={'map_producta.ag':'map_productb.ag','map_troopLista.ag':'map_troopListb.ag','map_map.pck/0':'map_map_static.ag/'}
def spec():
    o={};k=None
    for l in open('trans/img.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue        # '#=' 과 '@=' 은 gfxsp 에서 처리
        if l[0]=='[': k=l[1:-1];o[k]=[];continue
        a,b=l.split('=',1);b,*op=b.split(';')
        if a!='@': o[k].append((a,b,op))
    return o
def gray(a):
    al=a[...,3:]/255.;return cv2.cvtColor((a[...,:3]*al+110*(1-al)).astype('u1'),cv2.COLOR_RGB2GRAY)
K13=np.ones((13,13),'u1');K3=np.ones((3,3),'u1')
def text(t,font,ih,mw,ss=4,track=0):
    """잉크 높이 ih, 최대 폭 mw 의 덮임값(0~1) 배열"""
    sz=ih*ss
    for _ in range(4):
        f=ImageFont.truetype(font,int(round(sz)));b=f.getbbox('한글매')
        sz*=ih*ss/(b[3]-b[1])
    f=ImageFont.truetype(font,int(round(sz)));b=f.getbbox('한글매')
    x0,_,x1,_=f.getbbox(t);w=x1-x0+8;h=b[3]-b[1]+8*ss
    i=Image.new('L',(w,h));ImageDraw.Draw(i).text((4-x0,4*ss-b[1]),t,font=f,fill=255)
    W=min(mw,w/ss);i=i.resize((max(1,int(round(W))),h//ss),Image.BOX if W==w/ss else Image.LANCZOS)
    return np.asarray(i).astype(float)/255
_C={}
def fit(t,font,ih,ow,mw,ss=8,bold=0):
    """원본 잉크 폭 ow 를 채우도록 자간(최대 0.45자)·장평(0.8~1.08)을 맞춘 덮임값. 높이는 한글 최대 높이=ih"""
    k=(font,round(ih*ss,1))
    if k not in _C:
        f=ImageFont.truetype(font,400);b=f.getbbox('한글매행풀');_C[k]=ImageFont.truetype(font,400*ih*ss/(b[3]-b[1]))
    f=_C[k];b=f.getbbox('한글매행풀');P=[]
    for ch in t:
        if ch==' ': P.append(None);continue
        P.append((ch,f.getbbox(ch),f.getlength(ch)))
    sp=ih*ss*.36;adv=[];x=0;gap=0;n=0
    for q in P:
        if q is None: gap+=sp;continue
        if n: x+=gap;
        adv.append((q,x,n));x+=q[2];gap=0;n+=1
    l=adv[0][0][1][0];r=adv[-1][1]+adv[-1][0][1][2];w=(r-l)/ss;tr=0;sx=1
    nh=len(adv)-1
    if w<ow:
        if nh: tr=min((ow-w)/nh,ih*(.42 if nh==1 else .16 if nh<4 else .1))
        w2=w+tr*nh
        if w2<ow: sx=min(ow/w2,1.1)
    W=w+tr*nh
    if W*sx>mw: sx=mw/W
    H=b[3]-b[1];im=Image.new('L',(int(W*ss)+16*ss,H+8*ss));d=ImageDraw.Draw(im)
    for q,x,i in adv: d.text((8*ss+x-l+i*tr*ss,4*ss-b[1]),q[0],font=f,fill=255,stroke_width=int(round(bold*ss)))
    im=im.crop((7*ss,0,9*ss+int(W*ss),im.height))
    tw=max(1,int(np.ceil(im.width*sx/ss)));im=im.resize((tw*ss,im.height),Image.LANCZOS)
    return np.asarray(im.resize((tw,im.height//ss),Image.BOX)).astype(float)/255
def metal(a,M):
    """가로결 금속: 같은 줄의 성한 화소를 이어 메움"""
    H,W=M.shape;rng=np.random.default_rng(3)
    for y in np.where(M.any(1))[0]:
        ok=np.where(M[y]==0)[0];bad=np.where(M[y])[0]
        ok=ok[(ok>2)&(ok<W-3)&(a[y,ok,:3].mean(1)>60)]
        if len(ok)<4: ok=np.arange(W)[[3,-4]]
        for c in range(3):
            v=a[y,ok,c];sm=np.convolve(np.pad(v,4,'edge'),np.ones(9)/9,'valid');r=v-sm;r=r[np.abs(r)<12] if (np.abs(r)<12).any() else np.zeros(1)
            a[y,bad,c]=np.interp(bad,ok,sm)+(r[(bad*7+y)%len(r)] if c else r[(bad*7+y)%len(r)])
def put(a,c,cx,cy,col,rough=0,rng=None):
    h,w=c.shape;x=int(round(cx-w/2));y=int(round(cy-h/2))
    X0=max(x,0);Y0=max(y,0);X1=min(x+w,a.shape[1]);Y1=min(y+h,a.shape[0])
    m=c[Y0-y:Y1-y,X0-x:X1-x,None]
    if rough: m=m*(1-rough*rng.random(m.shape))
    r=a[Y0:Y1,X0:X1];r[...,:3]=r[...,:3]*(1-m)+np.array(col)*m
def erase(a,M,rng,bc,Z):
    """마스크 부분을 둘레 바탕색(bc 와 비슷한 화소, 테두리 Z 제외)의 평균과 결로 메움"""
    ys,xs=np.where(M)
    if not len(ys): return
    H,W=M.shape;y0,y1,x0,x1=max(ys.min()-6,0),min(ys.max()+7,H),max(xs.min()-10,0),min(xs.max()+11,W)
    p=a[y0:y1,x0:x1,:3].copy();m=M[y0:y1,x0:x1]>0
    for T in (26,45,90,999):
        v=(~m)&(Z[y0:y1,x0:x1]==0)&(np.abs(p-bc).max(2)<T)
        if v.sum()>40: break
    vf=v.astype(float);n=np.zeros_like(p);d=np.zeros_like(vf)
    for sg,wt in ((3,1),(8,1e-2),(40,1e-5)):
        n+=cv2.GaussianBlur(p*vf[...,None],(0,0),sg)*wt;d+=cv2.GaussianBlur(vf,(0,0),sg)*wt
    f=n/np.maximum(d,1e-12)[...,None];res=(p-f)[v];res=res[np.abs(res).max(1)<16]
    if len(res)>20: f=f+res[rng.integers(0,len(res),f.shape[:2])]*.7
    a[y0:y1,x0:x1,:3][m]=f[m]
def edit(a,key,items):
    rng=np.random.default_rng(1);H,W=a.shape[:2];g=gray(a);src=a.copy()
    hat={-1:cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,K13).astype(int),1:cv2.morphologyEx(g,cv2.MORPH_TOPHAT,K13).astype(int)}
    ln={}
    for s in hat:
        m=(hat[s]>30).astype('u1');q=np.zeros_like(m)
        for k in ((1,20),(19,1)):
            if W>=k[1] and H>=k[0]: q|=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones(k,'u1'))
        ln[s]=q
    for sel,t,op in items:
        ser='s' in op
        if 'v' in op:
            cx=124+28*int(sel);x,y,w,h=cx-10,57,20,71
        elif sel=='': x,y,w,h=3,3,W-6,H-6
        elif ',' in sel: x,y,w,h=map(int,sel.split(','))
        else:
            b=[BX[key][int(n)] for n in sel.split('+')];x=min(v[0] for v in b);y=min(v[1] for v in b)
            w=max(v[0]+v[2] for v in b)-x;h=max(v[1]+v[3] for v in b)-y
            if not ser: h=min(h,17)
        for o in op:
            if o[0]=='l': x+=int(o[1:]);w-=int(o[1:])
            if o[0]=='r': w=int(o[1:])
        s=1 if np.median(np.concatenate([g[max(y-2,0),x:x+w],g[y:y+h,max(x-2,0)]]))<80 else -1
        s=1 if 'W' in op else -1 if 'B' in op else s
        bx=g[y:y+h,x:x+w].astype(int);hs=np.bincount(bx.ravel(),minlength=256)
        if s>0: hs[110:]=0
        else: hs[:135 if sel!='' and not(H<=48 and np.ptp(np.median(src[y:y+h,x:x+w,:3].reshape(-1,3),0))<34) else 90]=0
        bg=int(np.convolve(hs,np.ones(17),'same').argmax());df=bx-bg
        bc=np.median(src[y:y+h,x:x+w,:3][np.abs(df)<10],0)
        L=np.zeros((H,W),'u1')
        if sel!='' and 'v' not in op and 'n' not in op:                          # 상자 밖으로 이어지는 긴 선 = 테두리
            n,lb,sc,_=cv2.connectedComponentsWithStats(ln[s],connectivity=4)
            for i in np.unique(lb[y:y+h,x:x+w]):
                if i and (sc[i][0]<x-3 or sc[i][0]+sc[i][2]>x+w+3 or sc[i][1]<y-3 or sc[i][1]+sc[i][3]>y+h+3): L[lb==i]=1
        L=cv2.dilate(L,K3)
        st=np.zeros((H,W),'u1');st[y:y+h,x:x+w]=(hat[s][y:y+h,x:x+w]>45)&(L[y:y+h,x:x+w]==0)
        n,lb,sc,_=cv2.connectedComponentsWithStats(st,connectivity=8)
        for i in range(1,n):                                  # 상자 가장자리에 걸린 세로 테두리 제외
            if sc[i][2]<=4 and sc[i][3]>=12 and (sc[i][0]<=x+3 or sc[i][0]+sc[i][2]>=x+w-3) and not ser and t not in('이','예'): L[lb==i]=1;st[lb==i]=0
        n,lb,sc,_=cv2.connectedComponentsWithStats(cv2.dilate(st,np.ones((3,5),'u1')))
        for i in range(1,n):                                  # 테두리 부스러기 제외
            if sc[i][3]<7 and sc[i][2]<7 and sc[i][4]<30 and ':' not in t and '/' not in t: st[lb==i]=0
        ys,xs=np.where(st)
        if not len(ys): print('글자 없음',key,sel,t);continue
        X0,X1,Y0,Y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
        r=src[ys,xs,:3];v=r.mean(1)*s;col=np.median(r[v>=np.quantile(v,.7)],0)
        wk=np.zeros((H,W),'u1');e=2
        yy,xx=max(Y0-e,0),max(X0-e,0);wk[yy:Y1+e,xx:X1+e]=(hat[s][yy:Y1+e,xx:X1+e]>14)&(L[yy:Y1+e,xx:X1+e]==0)
        M=cv2.dilate(st,np.ones((5,5),'u1'))&wk|st;M=cv2.dilate(M,K3)
        M&=(L==0).astype('u1')
        q=0 if ser or 'v' in op else 1;t_=np.zeros_like(M);t_[max(y-q,0):y+h+q,max(x-2*q,0):x+w+2*q]=1;M&=t_
        if 0: t_=M[y:y+h,x:x+w].copy();M[:]=0;M[y:y+h,x:x+w]=t_
        if sel=='' or 'f' in op: M[:]=0;M[y:y+h,x:x+w]=1
        mt=s<0 and np.ptp(bc)<34 and 70<bc.mean()<215 and H<=48
        if mt: metal(a,cv2.dilate(M,np.ones((5,9),'u1'))&(L==0))
        else: erase(a,M,rng,bc,L)
        if 'v' in op:
            for i,c in enumerate(t): put(a,text(c,G,15,18),cx,66.5+17*i,col)
            continue
        if op and any(o[0]=='h' for o in op): ih=next(int(o[1:]) for o in op if o[0]=='h');Y0,Y1=(Y0+Y1-ih)/2,(Y0+Y1+ih)/2
        ih=min(Y1-Y0,17.5 if not ser else 22);fx=any(o[0]=='h' for o in op)
        if not fx and not ser: ih=16.4 if ih>=13.6 else ih+.6
        ih=max(ih,9);ow=X1-X0
        mw=next((int(o[1:]) for o in op if o[0]=='w'),max(ow+(2 if ser else 6),24))
        if sel=='': mw=W-8
        if not ser and t in NARROW: ow=min(ow,NARROW[t])
        c=fit(t,S if ser else G,ih,ow if 'n' not in op and ('L' not in op or 'F' in op) else 0,mw,bold=.35 if ser else 0)
        REP.append((key,sel,t,(X0,Y0,X1,Y1)))
        put(a,c,X0+c.shape[1]/2-1 if 'L' in op else (X0+X1)/2,(Y0+Y1)/2,col,.18 if ser and h>14 and sel!='' else 0,rng)
NARROW={};REP=[]
def store(d,r,a,orig):
    """바뀐 픽셀만 CLUT 최근접으로 되돌려 레코드 픽셀열(선형 8bpp 인덱스) 생성"""
    nm,b,w,h,p,ps,c,cs=r
    x=np.frombuffer(ag.pix(d,r),np.uint8)
    if b==4: x=np.stack([x&15,x>>4],1).ravel()
    x=x[:w*h].reshape(h,w).copy()
    k=ag.clut(d,r)[:1<<b].astype(float);k=k[:cs//4] if cs//4<=16 else k;k=k.copy();k[:,3]=np.minimum(k[:,3]*2,255)
    ch=np.abs(a-orig).max(2)>.5;q=a[ch]
    if len(q):
        D=((q[:,None,:3]-k[None,:,:3])**2*[.3,.59,.11]).sum(2)*np.where(k[None,:,3]>0,1,1)+(q[:,None,3]-k[None,:,3])**2*.6
        x[ch]=D.argmin(1)
    return x
def rebuild(d,new):
    """new={레코드 번호: 인덱스 배열} → AG 데이터"""
    R=ag.recs(d);o=bytearray(d[:R[0][4]-0xf0]);b0=len(o);e=0
    for i,r in enumerate(R):
        nm,b,w,h,p,ps,c,cs=r;hd=bytearray(d[p-0xf0:p]);body=bytes(d[p:p+ps]);e=c+cs
        if i in new:
            x=new[i].ravel();fl=ag.flag(d,r);lin=x.astype(np.uint8)
            if b==4: lin=(lin[0::2]|lin[1::2]<<4).astype(np.uint8);assert not(fl&0x80000000 and False)
            old=ag.raw(d,r);z=np.frombuffer(old,np.uint8).copy()
            if fl&0x80000000 and b==8: z[ag._sw8(w,h).ravel()]=lin
            else: z[:len(lin)]=lin
            body=z.tobytes()
            if fl&0x02000000:
                body=struct.pack('<I',len(body))+ag.lz(body);body+=bytes(-len(body)%16)
            else: assert len(body)==ps or len(body)<=ps
            hd[12:16]=struct.pack('<I',len(body))
        o+=hd+body+d[c:c+cs]
    o+=d[e:];q=d.find(b'RTXT');sz,=struct.unpack('<I',d[q+4:q+8])
    o[q+4:q+8]=struct.pack('<I',sz+len(o)-len(d))
    return bytes(o)
def targets():
    sp=spec();o=dict(sp)
    for a,b in ALIAS.items():
        for k,v in sp.items():
            if k.startswith(a+'/' if a.endswith('.ag') else a+'_'):
                o[(b+'/' if a.endswith('.ag') else b)+k[len(a)+(1 if a.endswith('.ag') else 0):]]=v;BX[(b+'/' if a.endswith('.ag') else b)+k[len(a)+(1 if a.endswith('.ag') else 0):]]=BX.get(k)
    o.update({k:v for k,v in sp.items() if k.startswith('map_map_static')});BX.update(json.load(open('trans/boxes.json')))
    o['map_productb.ag/_000_seisan01b']=o.pop('map_productb.ag/_000_seisan01a');BX['map_productb.ag/_000_seisan01b']=BX['map_producta.ag/_000_seisan01a']
    o['map_productb.ag/_000_seisan01b']=o['map_productb.ag/_000_seisan01b']+[('66,60,108,18','전개 중 부대 수',[])]
    if 'map_troopListb.ag/_000_saihen01' in o: del o['map_troopListb.ag/_000_saihen01']
    return o
def files(prev=None):
    import gfxsp
    T=targets();by={}
    for k in list(T)+[k for k in gfxsp.SP if k not in T]: by.setdefault(k.split('/')[0],[]).append(k)
    out={}
    for f,ks in by.items():
        if f.endswith('.agc'):
            import agc
            pth='graphic/'+f.replace('battle_unit_','battle/unit/').replace('_','/',0 if 'battle_unit_' in f else 1);A=agc.AGC(open('work/fs/'+pth,'rb').read());E={}
            for k in ks:
                i=int(k.split('/')[1]);o=A.frame(i);a=o.copy();edit(a,k,T[k]);E[i]=(a,o)
            out[pth]=A.put(E)
            if prev:
                A=agc.AGC(out[pth]);os.makedirs(prev+'/'+f,exist_ok=True)
                for i in range(len(A.F)): Image.fromarray(A.frame(i).astype('u1'),'RGBA').save('%s/%s/%02d.png'%(prev,f,i))
            continue
        pth='graphic/'+f.replace('battle_unit_','battle/unit/').replace('_','/',0 if 'battle_unit_' in f else 1);d=open('work/fs/'+pth,'rb').read();con=d[:4]!=b'NSRV'
        E={i:x[1] for i,x in enumerate(ag.agp(d)[2])} if con else {'':d};ch={}
        for k in ks:
            n=k.split('/')[1];c,j,nm=n.split('_',2);c=int(c) if c else '';j=int(j)
            x=E[c];r=ag.recs(x)[j];a=np.array(ag.image(x,r)).astype(float);o=a.copy()
            if k in T: edit(a,k,T[k])
            if k in gfxsp.SP: gfxsp.SP[k](a)
            if k in gfxsp.SP2: gfxsp.SP2[k](a)
            ch.setdefault(c,{})[j]=store(x,r,a,o)
        N={c:rebuild(E[c],v) for c,v in ch.items()}
        out[pth]=ag.mkagp(d,N) if con else N['']
        if prev:
            for c,v in ch.items():
                for j in v:
                    r=ag.recs(N[c])[j];q='%s/%s/%s_%03d_%s.png'%(prev,f,c,j,r[0].split(chr(92))[-1].replace('.bmp','').replace('.png',''));os.makedirs(os.path.dirname(q),exist_ok=True);ag.image(N[c],r).save(q)
    return out
if __name__=='__main__':
    o=files('work/kimg')
    for k,v in o.items(): print(k,os.path.getsize('work/fs/'+k),len(v))
