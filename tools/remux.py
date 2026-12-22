"""PSS 다시 묶기(PS2 실기용): 원본의 팩·음성 배치는 그대로 두고 영상 패킷만 새로 만든다.
 - 영상 속 0 채움을 없애고 남는 패킷은 표준 패딩 스트림(0xBE)으로 바꿈
 - PTS/DTS 를 실제 그림 시작 위치에 맞춰 다시 씀
 - 새로 인코딩한 부분의 시퀀스 헤더에 양자화 행렬을 직접 적고 GOP 시각을 이어지게 고침
python tools/remux.py : (Japan).bin 과 (Korean).bin(또는 work/mov)의 영상 3개를 다시 묶어 (Korean).bin 에 기록"""
import re,struct,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def parse(d):
    p=0;L=[]
    while p<len(d)-3:
        assert d[p:p+3]==b'\0\0\1',p;c=d[p+3]
        n=14+(d[p+13]&7) if c==0xba else 4 if c==0xb9 else struct.unpack('>H',d[p+4:p+6])[0]+6
        L.append((c,p,n));p+=n
        if c==0xb9: break
    return L
def es_of(d): return b''.join(d[p+9+d[p+8]:p+n] for c,p,n in parse(d) if c==0xe0)
def tc(f): # 30장/초 GOP 시각(25비트)
    s=f//30;return (s//3600)<<19|(s//60%60)<<13|1<<12|(s%60)<<6|f%30
def clean(es):
    es=re.sub(b'\0{5,}(?=\1)',b'\0\0\0',es)
    def h(m):
        b=m.group();return b if b[11]&3 else b[:11]+bytes([b[11]|1])+b'\x10'*64
    es=bytearray(re.sub(b'(?s)\0\0\1\xb3.{8}',h,es));P,S=pics(es)
    for g,f in S: v=struct.unpack('>I',es[g+4:g+8])[0];es[g+4:g+8]=struct.pack('>I',tc(f)<<7|v&0x7f)
    return bytes(es)
def pics(es):
    """[(그림 묶음 시작(앞 헤더 포함), 0~그림 시작코드, 표시 순번, 형식)], [(GOP 위치, 첫 표시 순번)]"""
    P=[];S=[];base=0;n=0;st=None
    for m in re.finditer(b'\0\0\1[\0\xb3\xb8]',es):
        c=es[m.start()+3]
        if c==0xb3: st=m.start() if st is None else st;continue
        if c==0xb8: st=m.start() if st is None else st;base=len(P);S.append((m.start(),base));continue
        q=m.start();P.append((q if st is None else st,q,base+(es[q+4]<<2|es[q+5]>>6),es[q+5]>>3&7));st=None
    return P,S
def ts(v,m): return bytes([m<<4|v>>29&14|1,v>>22&255,v>>14&254|1,v>>7&255,v<<1&254|1])
def rd(b): return (b[0]>>1&7)<<30|b[1]<<22|(b[2]>>1)<<15|b[3]<<7|b[4]>>1
def mux(d,es,log=None):
    L=parse(d);V=[x for x in L if x[0]==0xe0];cap=[n-9-d[p+8] for c,p,n in V]
    org=es_of(d);PO,_=pics(org);PN,_=pics(es);assert len(PO)==len(PN),(len(PO),len(PN))
    eo=[x[0] for x in PO[1:]]+[len(org)];en=[x[0] for x in PN[1:]]+[len(es)]
    k=0;cum=0;D=[]
    for c in cap:
        cum+=c
        while k<len(eo) and eo[k]<=cum:k+=1
        D.append(en[k-1] if k else 0)
    need=D[:]
    for i in range(len(V)-2,-1,-1): need[i]=max(need[i],need[i+1]-cap[i+1])
    p0=V[0][1];dts0=rd(d[p0+14:p0+19]);pts0=rd(d[p0+9:p0+14])
    r=bytearray(d);pos=0;j=0;late=0;pad=0;starts=[x[1] for x in PN]
    for i,(_,p,n) in enumerate(V):
        if pos>=need[i] or pos>=len(es):
            r[p:p+n]=b'\0\0\1\xbe'+struct.pack('>H',n-6)+b'\xff'*(n-6);pad+=1;continue
        hl=d[p+8];m=min(cap[i],len(es)-pos);a=p+9+hl;H=bytearray(d[p:a])
        if 0<cap[i]-m<6: es+=bytes(cap[i]-m);m=cap[i]
        while j<len(starts) and starts[j]<pos: j+=1
        f=0;t=b''
        if j<len(starts) and starts[j]<pos+m:
            _,_,dp,ty=PN[j];pt=pts0+3000*dp;dt=dts0+3000*j
            f,t=(2,ts(pt,2)) if pt==dt or ty==3 else (3,ts(pt,3)+ts(dt,1))
        x=H[9+(10 if H[7]>>6==3 else 5 if H[7]>>6==2 else 0):] if H[7]&1 else b''
        H[7]=H[7]&0x3f|f<<6;H[9:]=(t+x).ljust(hl,b'\xff');r[p:a]=H;r[a:a+m]=es[pos:pos+m];pos+=m
        if m<cap[i]:
            q=a+m;z=p+n-q;r[p+4:p+6]=struct.pack('>H',a+m-p-6);r[q:q+z]=b'\0\0\1\xbe'+struct.pack('>H',z-6)+b'\xff'*(z-6)
        late=max(late,D[i]-pos)
    assert pos>=len(es);
    if log: print(log,'그림',len(PN),'패딩으로 바꾼 패킷',pad,'/',len(V),'늦은 바이트',late)
    return bytes(r)
def check(d):
    """시각이 그 패킷에서 처음 시작하는 그림과 맞는지, 긴 0 구간이 있는지"""
    es=es_of(d);P,_=pics(es);st=[x[1] for x in P];pos=j=bad=n=0;p0=next(p for c,p,_ in parse(d) if c==0xe0);b=rd(d[p0+9:p0+14])
    for c,p,z in parse(d):
        if c!=0xe0: continue
        q=z-9-d[p+8]
        while j<len(st) and st[j]<pos:j+=1
        on=j<len(st) and st[j]<pos+q;f=d[p+7]>>6
        if f or on: n+=1;bad+=not(f and on and rd(d[p+9:p+14])==b+3000*P[j][2])
        pos+=q
    z=[len(m.group()) for m in re.finditer(b'\0{3,}',es)]
    return dict(시각있는패킷=n,시각오류=bad,최장0=max(z))
if __name__=='__main__':
    import cdbin,eccn,numpy as np
    J=cdbin.src();K=J.replace('(Japan)','(Korean)');a=cdbin.CD(J);b=cdbin.CD(K);W=[]
    for m in('OPENING','NEWGAME','CREDIT'):
        l,z,_=a.files['MOVIE/%s.PSS'%m];o=a.read(l,z);k=b.read(l,z);q='work/mov/%s.PSS'%m;k=open(q,'rb').read() if os.path.exists(q) else k
        same=mux(o,es_of(o));print(m,'원본 재현',same==o,[i for i in range(len(o)) if same[i]!=o[i]][:5] if same!=o else '')
        r=mux(o,clean(es_of(k)),m);assert len(r)==z and [x for x in parse(r) if x[0]==0xbd]==[x for x in parse(o) if x[0]==0xbd]
        print('  원본',check(o),'\n  이전',check(k),'\n  새것',check(r));W.append((l,r))
        if len(sys.argv)>1: open(sys.argv[1]+'/%s.pss'%m,'wb').write(r)
    if '-n' in sys.argv: sys.exit()
    f=open(K,'r+b')
    for l,r in W:
        r+=bytes(-len(r)%2048);n=len(r)//2048;f.seek(l*2352);s=np.frombuffer(f.read(n*2352),np.uint8).reshape(-1,2352).copy()
        s[:,24:2072]=np.frombuffer(r,np.uint8).reshape(-1,2048)
        for i in range(0,n,4000): s[i:i+4000]=eccn.fix(s[i:i+4000].copy())
        f.seek(l*2352);f.write(s.tobytes())
    f.close();print('기록 완료')
