"""AG(NSRV/RTXT) 이미지, AGP/PCK(LZ) 컨테이너 읽기"""
import struct,sys,os,glob
import numpy as np
from PIL import Image
import numba
def unlz(d,p,n):
    """c<0x80: 리터럴 c바이트, 그 외 [길이][16비트 위치] - 위치는 base(출력-64KB)부터의 거리"""
    o=bytearray();base=0
    while len(o)<n:
        c=d[p]
        if c<0x80: o+=d[p+1:p+1+c];p+=1+c;continue
        if len(o)-base>0x10000: base=len(o)-0x10000
        a=base+(d[p+1]|d[p+2]<<8)
        if c&0x7c==0x7c: L=((c&3)<<8|d[p+3])+0x80;p+=4
        else: L=(c&0x7f)+4;p+=3
        for i in range(a,a+L): o.append(o[i])
    return bytes(o),p
@numba.njit
def _lz(s,out,dep):
    n=len(s);HB=1<<16
    head=np.full(HB,-1,np.int64);prev=np.full(n+1,-1,np.int64)
    def_h=0;p=0;q=0;lit=0;base=0
    def h(i): return ((s[i]*0x9E5F+s[i+1]*0x3D4D+s[i+2]*0x1F35+s[i+3]*0x6A09)^(s[i+2]<<7))&(HB-1)
    def find(i,bs):
        bl=3;ba=-1
        if i+4>n: return 0,-1
        c=head[h(i)];k=0;mx=min(n-i,0x47f)
        while c>=0 and c>=bs and k<dep:
            if i-c>=4:
                l=0
                while l<mx and s[c+l]==s[i+l]: l+=1
                if l>bl: bl=l;ba=c
                if l>=mx: break
            c=prev[c];k+=1
        return (bl,ba) if ba>=0 else (0,-1)
    def ins(i):
        if i+4<=n: x=h(i);prev[i]=head[x];head[x]=i
    while p<n:
        b2=base if p-base<=0x10000 else p-0x10000
        L,a=find(p,b2)
        if a>=0 and a-b2>0xffff: L=0
        if L>=4 and p+1<n:          # 한 칸 지연 비교
            ins(p); b3=base if p+1-base<=0x10000 else p+1-0x10000
            L2,a2=find(p+1,b3)
            if L2>L+1 and a2-b3<=0xffff: L=0
            done=True
        else: ins(p);done=True
        if L<4:
            lit+=1;p+=1
            if lit==127:
                out[q]=lit;q+=1
                for i in range(p-lit,p): out[q]=s[i];q+=1
                lit=0
            continue
        if lit:
            out[q]=lit;q+=1
            for i in range(p-lit,p): out[q]=s[i];q+=1
            lit=0
        base=b2;k=a-base
        if L>=0x80:
            m=L-0x80;out[q]=0x80|0x7c|(m>>8);out[q+1]=k&255;out[q+2]=k>>8;out[q+3]=m&255;q+=4
        else:
            if L-4>=0x7c: L=0x7f
            out[q]=0x80|(L-4);out[q+1]=k&255;out[q+2]=k>>8;q+=3
        for i in range(p+1,p+L): ins(i)
        p+=L
    if lit:
        out[q]=lit;q+=1
        for i in range(p-lit,p): out[q]=s[i];q+=1
    return q
def lz(s,dep=256):
    a=np.frombuffer(s,np.uint8).astype(np.int64);o=np.zeros(len(a)*2+64,np.uint8)
    return o[:_lz(a,o,dep)].tobytes()
def agp(d):
    """컨테이너 → (헤더, 항목표, [(위치,풀린 데이터)])  표 값 = 플래그<<24 | 항목 끝 바이트"""
    n,=struct.unpack('<I',d[:4]); al=max(4,1<<(n>>24)); n&=0xffffff
    t=struct.unpack('<%dI'%n,d[4:4+4*n]); p=-(-(4+4*n)//al)*al; r=[]
    for i in range(n):
        if t[i]>>24&0x80:
            z,=struct.unpack('<I',d[p:p+4]); o,q=unlz(d,p+4,z)
        else: o=bytes(d[p:(t[i]&0xffffff)+1])
        r.append((p,o)); p=-(-((t[i]&0xffffff)+1)//al)*al
    return al,t,r
def mkagp(d,new):
    """new={번호:데이터} 를 바꿔 다시 묶음"""
    al,t,r=agp(d); o=bytearray(d[:r[0][0]])
    for i,(p,x) in enumerate(r):
        while len(o)%al: o.append(0)
        e=(t[i]&0xffffff)+1
        if i in new:
            o+=(struct.pack('<I',len(new[i]))+lz(new[i])) if t[i]>>31 else new[i]
        else: o+=d[p:e]
        o[4+4*i:8+4*i]=struct.pack('<I',(t[i]&0xff000000)|(len(o)-1))
    while len(o)%4: o.append(0)
    return bytes(o)
def recs(d):
    """RTXT 레코드: (이름,bpp,w,h,픽셀위치,픽셀크기,CLUT위치,CLUT크기)"""
    out=[];p=0
    while True:
        p=d.find(b'RTXT' if not out else b'NSRV',p)   # 파일당 RTXT 하나
        if p<0 or out: break
        sz,n=struct.unpack('<2I',d[p+4:p+12]); r=p+16
        for i in range(n):
            if r+0xf0>len(d): break
            fl,b,w,h=struct.unpack('<4I',d[r+0x60:r+0x70]); ps,=struct.unpack('<I',d[r+12:r+16]); cs,=struct.unpack('<I',d[r+0xa4:r+0xa8])
            nm=d[r+0xb0:r+0xf0].split(b'\0')[0].decode('latin1')
            out.append((nm,b,w,h,r+0xf0,ps,r+0xf0+ps,cs)); r+=0xf0+ps+cs
        p+=4
    return out
def _sw8(w,h):
    """PSMT8 을 PSMCT32 로 올린 배치 → 픽셀별 바이트 위치"""
    y,x=np.mgrid[0:h,0:w]
    return (y&~15)*w+(x&~15)*2+((((y&~3)>>1)+(y&1))&7)*w*2+((x+(((y+2)>>2)&1)*4)&7)*4+((y>>1)&1)+((x&8)>>2)
def flag(d,rec): return struct.unpack('<I',d[rec[4]-0x90:rec[4]-0x8c])[0]
def raw(d,rec):
    nm,b,w,h,a,ps,c,cs=rec
    if flag(d,rec)&0x02000000: return unlz(d,a+4,struct.unpack('<I',d[a:a+4])[0])[0]
    return bytes(d[a:a+ps])
def pix(d,rec):
    """선형 픽셀 바이트열"""
    nm,b,w,h,a,ps,c,cs=rec; x=raw(d,rec)
    if flag(d,rec)&0x80000000 and b==8: x=np.frombuffer(x,np.uint8)[_sw8(w,h)].tobytes()
    return x
def clut(d,rec):
    nm,b,w,h,a,ps,c,cs=rec
    k=np.frombuffer(d[c:c+cs],np.uint8).reshape(-1,4).astype(int)
    if len(k)>16:                       # CSM1: 8~15 <-> 16~23 교환
        k=np.vstack([k,np.zeros((256-len(k),4),int)]);i=np.arange(256);k=k[(i&~24)|(i&8)<<1|(i&16)>>1]
    return k
def image(d,rec):
    nm,b,w,h,a,ps,c,cs=rec
    x=np.frombuffer(pix(d,rec),np.uint8)
    if b==4: x=np.stack([x&15,x>>4],1).ravel()
    if b in(4,8):
        x=x[:w*h].reshape(h,w); k=clut(d,rec); k=np.vstack([k,np.zeros((256-len(k),4),int)])
        im=k[x].astype(np.uint8); im[...,3]=np.minimum(k[x][...,3]*2,255); return Image.fromarray(im,'RGBA')
    if b==32:
        x=x[:w*h*4].reshape(h,w,4).copy(); x[...,3]=np.minimum(x[...,3].astype(int)*2,255); return Image.fromarray(x,'RGBA')
    return None
if __name__=='__main__':
    for f in sorted(glob.glob('work/fs/graphic/**/*.ag*',recursive=True)+glob.glob('work/fs/graphic/**/*.pck',recursive=True)):
        f=f.replace('\\','/'); b=f[len('work/fs/graphic/'):]
        if os.path.isdir('work/img/'+b.replace('/','_')) or any(x in b for x in sys.argv[1:]): continue   # ONLY 아직 안 뽑은 것
        d=open(f,'rb').read()
        if len(d)<64: print('빈 파일',f,len(d));continue
        L=[('',d)] if d[:4]==b'NSRV' else [('%d'%i,x[1]) for i,x in enumerate(agp(d)[2])]
        for k,x in L:
            R=recs(x)
            print(b,k,len(x),[(r[0],r[1],r[2],r[3]) for r in R][:400])
            for j,r in enumerate(R):
                im=image(x,r)
                if im: q='work/img/%s/%s_%03d_%s'%(b.replace('/','_'),k,j,r[0].split(chr(92))[-1].replace('.bmp','')); os.makedirs(os.path.dirname(q),exist_ok=True); im.save(q+('' if q.endswith('.png') else '.png'))
