"""동영상 자막 한글화: python tools/movie.py NEWGAME|OPENING [pv]   → work/mov/<이름>.PSS (원본과 같은 크기)"""
import sys,os,re;sys.path.insert(0,'tools')
import subprocess,struct,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import imageio_ffmpeg
FF=imageio_ffmpeg.get_ffmpeg_exe();W,H=640,448
def packets(d):
    i=0
    while i<len(d)-4:
        if d[i:i+3]!=b'\0\0\1': i=d.find(b'\0\0\1',i);
        if i<0: return
        s=d[i+3]
        if s==0xba: i+=14+(d[i+13]&7);continue
        if s==0xb9: return
        n=struct.unpack('>H',d[i+4:i+6])[0]
        if s==0xe0: yield i+9+d[i+8],i+6+n
        i+=6+n
def es_of(d): return b''.join(d[a:b] for a,b in packets(d))
def put_es(d,es):
    o=0;r=bytearray(d)
    for a,b in packets(d): r[a:b]=es[o:o+b-a];o+=b-a
    assert o==len(es);return bytes(r)
def decode(es):
    """(n,H*3/2,W) yuv420p"""
    p=subprocess.run([FF,'-v','error','-f','mpegvideo','-i','-','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','yuv420p','-'],input=es,capture_output=True)
    return np.frombuffer(p.stdout,'u1').reshape(-1,H*3//2,W).copy()
def gops(es):
    st=[m.start() for m in re.finditer(b'\0\0\1\xb3',es)]
    if not st or len(st)<3: st=[m.start() for m in re.finditer(b'\0\0\1\xb8',es)]
    st[0]=0;e=len(es)-4 if es.endswith(b'\0\0\1\xb7') else len(es)
    return list(zip(st,st[1:]+[e]))
def units(es):
    ps=[m.start() for m in re.finditer(b'\0\0\1\0',es)];c=[]
    for a,b in zip(ps,ps[1:]):
        h=[x for x in(es.find(b'\0\0\1\xb3',a,b),es.find(b'\0\0\1\xb8',a,b)) if x>=0];c.append(min(h) if h else b)
    return c+[len(es)]
def spread(enc,org):
    """남는 자리는 그림마다 나눠 0으로 채움(디코더 버퍼 흐름을 원본과 비슷하게)"""
    c=units(enc);o=units(org);assert len(c)==len(o),(len(c),len(o));pad=len(org)-len(enc)
    sz=lambda v:[x-y for x,y in zip(v,[0]+v)];need=[max(0,b-a) for a,b in zip(sz(c),sz(o))];t=sum(need) or 1
    add=[n*pad//t for n in need] if t>=pad else [n+(pad-t)//len(need) for n in need];add[-1]+=pad-sum(add)
    r=bytearray();p=0
    for x,a in zip(c,add): r+=enc[p:x]+bytes(a);p=x
    return bytes(r)
def hdr(es):
    h=es[es.find(b'\0\0\1\xb3'):][:12];pi=re.search(b'\0\0\1\xb5[\x80-\x8f]',es).start();x=es.find(b'\0\0\1\xb5')
    e=es[pi+4:pi+9]
    return dict(rate=((h[8]<<10)|(h[9]<<2)|(h[10]>>6))*400,vbv=(((h[10]&31)<<5)|(h[11]>>3))*16384,dc=8+(e[2]>>2&3),fs=e[2]&3,tff=e[3]>>7,fpfd=e[3]>>6&1,qt=e[3]>>4&1,ivlc=e[3]>>3&1,alt=e[3]>>2&1,progseq=es[x+5]>>3&1,progf=e[4]>>7)
def enc(fr,q,h):
    c=[FF,'-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s','640x448','-r','30','-i','-','-c:v','mpeg2video','-pix_fmt','yuv420p','-qscale:v',str(q),'-qmin','1','-qmax','28','-g','15','-bf','2','-sc_threshold','1000000000',
       '-intra_vlc',str(h['ivlc']),'-non_linear_quant',str(h['qt']),'-dc',str(h['dc']),'-maxrate',str(h['rate']),'-bufsize',str(h['vbv']),'-seq_disp_ext','never',*(['-flags','+cgop'] if h['progseq'] or h['progf'] else ['-flags','+cgop+ildct+ilme','-vf','setfield=%s'%('tff' if h['tff'] else 'bff')]),'-alternate_scan',str(h['alt']),'-f','mpeg2video','-']
    r=subprocess.run(c,input=fr.tobytes(),capture_output=True);assert r.returncode==0,r.stderr.decode()[-500:]
    e=r.stdout;return e[:-4] if e.endswith(b'\0\0\1\xb7') else e
def ink(t,size,sp=0,font='NanumSquareNeo-dEb.ttf',maxw=600):
    """(덮임 0~1) 글자 줄. sp=자간"""
    S=4;f=ImageFont.truetype(font,size*S);x=40;i=Image.new('L',(W*S*2,size*S*2));d=ImageDraw.Draw(i)
    for c in t: d.text((x,size*S//2),c,font=f,fill=255);x+=f.getlength(c)+sp*S
    i=i.crop((0,0,int(x+40),i.height)).resize((int(x+40)//S,i.height//S),Image.BOX)
    if i.width>maxw: i=i.resize((maxw,i.height),Image.LANCZOS)
    return np.asarray(i)/255.
def subtitle(F,f0,f1,ref,lines,size=21,sp=2.6):
    """F[f0:f1] 에서 ref=(a,b) 구간(모두 찍힌 상태)으로 글자 모양을 얻어 지우고 한글을 같은 속도로 찍는다. lines=[(y0,y1,글)]"""
    y0,y1,_=lines[0];v=np.array([F[k,y0:y1,230:410].max() for k in range(f0,f1)]);mid=(ref[0]+ref[1])//2-f0-40       # 어두워지기 직전 구간
    r1=f0+int(np.where(v[mid:]<v.max()*.96)[0][0])+mid;ref=(r1-12,r1);print('기준',ref)
    mn=F[ref[0]:ref[1]:2,:H].min(0);th=cv2.morphologyEx(mn,cv2.MORPH_TOPHAT,np.ones((11,11),'u1'))
    for y0,y1,t in lines:
        a,b=y0-3,y1+4;M=np.zeros((H,W),'u1');M[a:b]=((th[a:b]>55)&(mn[a:b]>215))
        n,lb,sc,_=cv2.connectedComponentsWithStats(cv2.dilate(M,np.ones((5,9),'u1')))
        for i in range(1,n):
            if sc[i][4]<60 or sc[i][2]<14 and sc[i][3]>=b-a-2: M[lb==i]=0
        if not M.any(): raise SystemExit('글자 못 찾음 %s %s %s'%(t,th[a:b].max(),mn[a:b].max()))
        xs=np.where(M.any(0))[0];x0,x1=xs[0],xs[-1]
        D=cv2.dilate(M,np.ones((7,7),'u1'));D=np.maximum(D,np.roll(cv2.dilate(M,np.ones((11,11),'u1')),(2,2),(0,1)));R=cv2.dilate(M,np.ones((7,7),'u1'))&(1-cv2.dilate(M,np.ones((3,3),'u1')))
        bins=np.linspace(x0,x1+1,max(4,(x1-x0)//12)+1).astype(int);core=((M>0)&(mn>np.percentile(mn[M>0],35))).astype('u1')
        cb=[(np.where(core[:,u:v]),np.where(R[:,u:v]),u) for u,v in zip(bins,bins[1:])];cb=[(c,r,u) for c,r,u in cb if len(c[0])>4]
        def con(g): return np.array([np.median(g[c[0],c[1]+u].astype(float))-np.median(g[r[0],r[1]+u]) for c,r,u in cb])
        rc=np.median([con(F[k]) for k in range(ref[0],ref[1],3)],0)
        K=ink(t,size,sp);kh,kw=K.shape;ky=int(round((y0+y1)/2-kh/2));kx=int(round((x0+x1)/2-kw/2));G=np.zeros((H,W));G[ky:ky+kh,kx:kx+kw]=K
        SH=np.clip(cv2.GaussianBlur(G,(0,0),1.8)*1.9,0,.85);cc=np.where(G.max(0)>.2)[0];k0,k1=cc[0],cc[-1]+1
        V=np.array([np.clip(con(F[k])/np.maximum(rc,20),0,1) for k in range(f0,f1)])        # (프레임, 칸)
        full=ref[0]-f0;P=np.zeros(f1-f0);on=V>.45
        for k in range(f1-f0):
            if k>=full: P[k]=1;continue
            # 왼쪽부터 이어서 보이는 칸 수
            m=0
            while m<len(cb) and (on[k,m] or (m+1<len(cb) and on[k,m+1] and m>0)): m+=1
            P[k]=m/len(cb)
        for k in range(1,full): P[k]=np.median(P[max(0,k-2):k+3])
        P[:full]=np.maximum.accumulate(P[:full]);P=np.convolve(np.pad(P,2,'edge'),np.ones(5)/5,'valid')
        st=np.argmax(P>0);print(t,'칸',len(cb),'시작',f0+st,'완료',f0+int(np.argmax(P>.99)),'x',x0,x1,kx,kx+kw)
        lv0=np.median([np.median(F[k,:H][core>0]) for k in range(ref[0],ref[1],3)])
        for k in range(f1-f0):
            if P[k]<=0: continue
            g=F[f0+k];al=1.
            if k>=ref[1]-f0:
                al=float(np.clip(np.median(V[k]),0,1))
                lv=np.median(g[:H][core>0])
            else: lv=lv0
            fx=x0+(x1-x0)*min(1,P[k]+.02)+16;m=D.copy();m[:,int(fx):]=0
            lo,hi=a-16,b+16;g[lo:hi]=cv2.inpaint(g[lo:hi].copy(),m[lo:hi],4,cv2.INPAINT_TELEA)
            if k>=ref[1]-f0 and lv<24: continue
            kf=k0+(k1-k0)*P[k];wp=np.clip((kf-np.arange(W))/8+.5,0,1) if P[k]<1 else 1
            s=(SH*wp)[lo:hi];i_=(G*wp)[lo:hi];y=g[lo:hi].astype(float)
            # 사라질 때: 배경과 글자가 함께 어두워지므로 글자 밝기만 따라간다
            y=y*(1-s)+16*s;y=y*(1-i_)+min(235,lv*1.0 if k>=ref[1]-f0 else 235)*i_
            g[lo:hi]=np.clip(y,0,255).round()
def finish(name,F0,F,es,d):
    G=gops(es);nf=[len(re.findall(b'\0\0\1\0',es[a:b])) for a,b in G];fs=np.cumsum([0]+nf);assert fs[-1]==len(F),(fs[-1],len(F))
    h=hdr(es);print(h);ch=np.array([not np.array_equal(a,b) for a,b in zip(F0,F)]);need=[ch[fs[i]:fs[i+1]].any() for i in range(len(G))]
    out=bytearray();g=0;log=[]
    while g<len(G):
        if not need[g]: out+=es[G[g][0]:G[g][1]];g+=1;continue
        e=g
        while e+1<len(G) and need[e+1] and e-g<11: e+=1
        org=es[G[g][0]:G[e][1]]
        for q in (2,3,4,5,6,7,8,10,12,15,19,24,28):
            x=enc(F[fs[g]:fs[e+1]],q,h)
            if len(x)<=len(org): break
        assert len(x)<=len(org);log.append(q);out+=spread(x,org);g=e+1
    out+=es[G[-1][1]:];assert len(out)==len(es);print('품질',log)
    r=put_es(d,bytes(out));assert len(r)==len(d);open('work/mov/%s.PSS'%name,'wb').write(r)          # 배포 전에 remux.py 로 다시 묶음(build.py)
NG=[(40,245,(205,222),[(200,219,'1939년,'),(259,280,'유럽에서 발발한 제2차 세계대전…')]),
 (250,650,(595,618),[(140,159,'머나먼 땅에서'),(170,189,'격렬한 전투가 벌어지고 있을 무렵,'),(260,279,'일본은 아시아 여러 나라에 파병을 거듭하며'),(290,309,'그 세력을 확대하고 있었다.')]),
 (665,978,(915,938),[(310,330,'이를 우려한 미합중국은'),(340,360,'대항책으로 일본과의 통상 조약을 파기하고'),(369,390,'경제 제재를 발동하기에 이르렀다.')]),
 (978,1540,(1480,1500),[(140,160,'자원 수입의 길이 끊겨'),(170,190,'국력을 유지하기 위한 자원을'),(200,220,'남태평양에서 구할 수밖에 없게 된 일본…'),(260,280,'미국은 태평양 함대를 서해안에서'),(290,310,'하와이 진주만으로 이동시켜'),(320,340,'일본의 움직임을 견제한다….')]),
 (1540,1715,(1660,1680),[(230,250,'1941년, 일본은 어떤 결단을 내렸다.')]),
 (1750,2060,(1985,2010),[(200,220,'미국과의 개전…'),(230,250,'수많은 비극을 낳는 결말이 된'),(260,280,'태평양 전쟁의 발발이다.')]),
 (2040,2206,(2135,2155),[(190,210,'그 결말은 역사의 필연이었는가?')]),
 (2265,2490,(2420,2440),[(215,235,'만약,'),(245,265,'그 역사의 흐름이 바뀌었다면…?')])]
if __name__=='__main__':
    n=sys.argv[1];d=open('work/org/MOVIE/%s.PSS'%n,'rb').read();es=es_of(d);F0=decode(es);F=F0.copy();print(n,F.shape)
    if n=='NEWGAME':
        for b in NG: subtitle(F,*b)
        idx=[100,130,160,215,232,320,400,480,560,610,760,900,945,1000,1150,1300,1490,1522,1640,1700,1850,2000,2030,2100,2170,2330,2430,2470]
    elif n=='CREDIT':
        import movcr;idx=movcr.run(F)
    else:
        import movop;idx=movop.run(F)
    s=Image.new('RGB',(640*4,448*((len(idx)+3)//4)))
    for i,k in enumerate(idx): s.paste(Image.fromarray(cv2.cvtColor(F[k],cv2.COLOR_YUV2RGB_I420)),(i%4*640,i//4*448))
    s.resize((s.width//2,s.height//2)).save('work/s.png')
    if 'pv' not in sys.argv: finish(n,F0,F,es,d)
