"""번역문 → 게임 파일 바이트. files() = {PTFS 경로: 바이트}, elf(bytearray) 수정"""
import os,re,glob
import ko
R=ko.R;T=os.path.join(R,'trans');FS=os.path.join(R,'work','fs')
rd=lambda p:open(os.path.join(FS,p),'rb').read()
tr=lambda n:open(os.path.join(T,n),encoding='utf8').read()
def w(s): return sum(1 if ord(c)<128 else 2 for c in s)
def wrap(s,n):
    out=[];l=''
    for x in s.split(' '):
        if l and w(l)+1+w(x)>n: out.append(l);l=x
        else: l=l+' '+x if l else x
    return out+[l]
WID=lambda n:34 if n.startswith('pro') else 48
def camp():
    o={};cur=None
    secs=re.split(r'^#(.+)\n',tr('camp.txt'),flags=re.M)[1:]
    for names,body in zip(secs[::2],secs[1::2]):
        for n in names.split():
            L=[]
            for l in body.rstrip('\n').split('\n'):
                L+= [l] if l.startswith(' ') else wrap(l,WID(n)) if l else ['']
            while n.startswith('pro') and len(L)>13 and '' in L: L.remove('')
            if n.startswith('pro') and len(L)>13: print('긴 브리핑',n,len(L))
            t='\r\n'.join(L)
            if L[-1]=='$': t+='EOF'
            elif n.startswith(('pro','pete')): t+='\r\nEOF'
            o['camp/%s.txt'%n]=ko.enc(t)
    return o
def U():
    a=[l.split('|') for l in tr('units.txt').strip('\n').split('\n')]
    d=rd('camp/unit.prm');z=lambda o,n:d[o:o+n].split(b'\0')[0].decode('cp932')
    N=[z(16+597*k,24) for k in range(195)];assert len(a[0])==195,len(a[0])
    u=dict(zip(N,a[0]));P=['対空攻撃パック','対地攻撃パック','対艦攻撃パック','対潜攻撃パック'];W={}
    for k in range(195):
        for p in range(4):
            for x in range(4): W.setdefault(z(16+597*k+77+126*p+18+27*x,16))
    assert len(W)==len(a[2]),(len(W),len(a[2]))
    return N,u,dict(zip(P,a[1])),dict(zip(W,a[2]))
def put(b,o,n,s,full=False):
    e=ko.enc(s)
    assert len(e)<=n-(0 if full else 1),(hex(o),n,len(e),s)
    b[o:o+n]=e.ljust(n,b'\0')
def files():
    o=camp();N,u,P,W=U()
    b=bytearray(rd('camp/unit.prm'))
    for k in range(195):
        r=16+597*k;put(b,r,24,u[N[k]])
        for p in range(4):
            q=r+77+126*p;put(b,q,18,list(P.values())[p])
            for x in range(4):
                c=q+18+27*x;put(b,c,16,W[bytes(b[c:c+16]).split(b'\0')[0].decode('cp932')],1)
    o['camp/unit.prm']=bytes(b)
    b=bytearray(rd('camp/teradat0.prm'));D=dict(l.split('=') for l in tr('terrain.txt').split('\n') if l)
    for i in range(263,1900,20):
        s=bytes(b[i:i+14]).split(b'\0')[0].decode('cp932')
        put(b,i,14,D[s])
    o['camp/teradat0.prm']=bytes(b)
    b=bytearray(rd('camp/powerup.prm'));L=tr('powerup.txt').strip().split('|');assert len(L)==72,len(L)
    for i,s in enumerate(L): put(b,i*32,24,s)
    o['camp/powerup.prm']=bytes(b)
    M={}
    for l in tr('map.txt').split('\n'):
        if l: a,c=l.split('=');M[a]=c.replace('\\n','\n') if 0 else c
    for a,c in u.items():
        e=a.encode('cp932')[:16];M.setdefault(e.decode('cp932','ignore'),c)
    op=tr('opname.txt').strip().split('|');assert len(op)==30
    for i in range(1,31):
        n='mapdata/%02d.map'%i;b=bytearray(rd(n));put(b,3088,32,op[i-1])
        for q in [20216+40*j for j in range(5)]+list(range(90088,len(b)-16,56)):
            s=bytes(b[q:q+16]).split(b'\0')[0]
            if not s: continue
            t=s.decode('cp932','ignore')
            if t not in M: print('맵 이름 없음',n,q,repr(t));continue
            e=ko.enc(M[t])
            if len(e)>16:
                c=M[t]
                while len(ko.enc(c))>16:c=c[:-1]
                cut.setdefault(M[t],c.rstrip());e=ko.enc(CUT.get(M[t],c.rstrip()))
            b[q:q+16]=e.ljust(16,b'\0')
        o[n]=bytes(b)
    b=bytearray(rd('graphic/system/icon/icon.sys'))
    b[6:8]=(24).to_bytes(2,'little');b[192:260]='ＤＡＩＳＥＮＲＹＡＫＵ１９４１'.encode('cp932').ljust(68,b'\0')
    o['graphic/system/icon/icon.sys']=bytes(b)
    return o
cut={}
CUT={'P-39 에어라코브라':'P-39에어라코브라','C-47 스카이트레인':'C-47스카이트레인','M15A1 자주대공포':'M15A1 자주대공','M4A1 중형전차':'M4A1 중형전차','M10 대전차자주포':'M10 대전차자주','노스캐롤라이나급':'노스캐롤라이나','커먼스먼트베이급':'커먼스먼트베이','사우스다코타급':'사우스다코타급','인디펜던스급':'인디펜던스급'}
KB=None
def elf(b):
    E={}
    for l in tr('elf.txt').split('\n'):
        if l: a,c=l.split('|',1);E[int(a,16)]=c
    _,_,_,W=U();bad=0;miss=[]
    for l in open(os.path.join(R,'work','elf_src.tsv'),encoding='utf8'):
        a=l.rstrip('\n').split('\t');o=int(a[0],16)
        if o<0xc0000: continue
        s=eval(a[2]);t=None
        if o in E:
            t=E[o]
            if t[0]=='=':t=E[int(t[1:],16)]
            t=t.replace('\\n','\n')
        elif 0xcfe50<=o<=0xd0970:
            t=W.get(s) or s.replace('機銃','기총').replace('機関砲','기관포').replace('爆弾','폭탄').replace('魚雷','어뢰').replace('高角砲','고각포').replace('高射砲','고사포').replace('榴弾砲','유탄포').replace('砲','포')
        if t is None: miss.append((a[0],s[:14]));continue
        e=ko.enc(t);n=int(a[1])
        if len(e)>n: print('길이 초과',a[0],n,len(e),t);bad+=1;continue
        b[o:o+n]=e.ljust(n,b'\0')
    import patch;patch.apply(b)
    return miss
if __name__=='__main__':
    f=files();print(len(f),cut)
    b=bytearray(open(R+'/work/org/SLPS_202.28','rb').read());m=elf(b);print([x for x in m if not 0xd9d60<=int(x[0],16)<=0xdacb0])
