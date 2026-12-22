"""전체 빌드: python tools/build.py  → 원본과 같은 폴더에 (Korean).bin/.cue"""
import os,sys,shutil,struct,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cdbin,ptfs,eccn,ko,text,remux
R=ko.R
def main():
    src=cdbin.src();dst=src.replace('(Japan)','(Korean)')
    cd=cdbin.CD(src);W={}                                # 논리섹터 → 2048바이트
    def put(lba,data):
        data=data+b'\0'*(-len(data)%2048)
        for i in range(0,len(data),2048): W[lba+i//2048]=data[i:i+2048]
    elf=bytearray(open(R+'/work/org/SLPS_202.28','rb').read())
    F=text.files();text.elf(elf)
    c=R+'/work/fonts.npz.cache'
    if os.path.exists(c) and os.path.getmtime(c)>os.path.getmtime(R+'/tools/ko.py'):
        import pickle;fo=pickle.load(open(c,'rb'))
    else:
        import pickle;fo=ko.fonts(bytes(elf));pickle.dump(fo,open(c,'wb'))
    F.update(fo)
    try:
        import gfx;F.update(gfx.files())
    except ImportError: pass
    for q in os.environ.get('SKIP','').split(): F={k:v for k,v in F.items() if q not in k}   # 원인 찾기용
    t=ptfs.PT(R+'/work/org/PTFS.PT');pt=bytearray(t.d);pb=cd.files['PTFS.PB'][0]
    nul,nz,_=cd.files['MOVIE/NULL.PSS'] if 'MOVIE/NULL.PSS' in cd.files else cd.files['NULL.PSS'];free=nul
    for n,d in F.items():
        i,a,b,z=t.files[n];need=(len(d)+2047)//2048
        if need>b-a+1:                                    # 자리 초과: 더미 NULL.PSS 영역으로 이동
            print('이동',n,z,len(d));a=free-pb;b=a+need-1;free+=need
            struct.pack_into('<2I',pt,20+i*24+12,a,b)
        struct.pack_into('<I',pt,20+i*24+20,len(d));put(pb+a,d)
    put(cd.files['PTFS.PT'][0],bytes(pt));put(cd.files['SLPS_202.28'][0],bytes(elf))
    for m in ('OPENING','NEWGAME','CREDIT'):
        p=R+'/work/mov/%s.PSS'%m
        if os.path.exists(p):
            l,z,_=cd.files['MOVIE/%s.PSS'%m];o=cd.read(l,z);d=remux.mux(o,remux.clean(remux.es_of(open(p,'rb').read())),m);assert len(d)==z,(m,len(d),z);put(l,d)
    if not os.path.exists(dst) or os.path.getsize(dst)!=os.path.getsize(src): shutil.copyfile(src,dst)
    st=R+'/work/built.lst';old=set(map(int,open(st).read().split())) if os.path.exists(st) and os.path.exists(dst) else set()
    f=open(dst,'r+b')
    with open(src,'rb') as s:
        for l in old-set(W): s.seek(l*2352);f.seek(l*2352);f.write(s.read(2352))
        L=sorted(W)
        for k in range(0,len(L),4000):
            g=L[k:k+4000];a=np.empty((len(g),2352),np.uint8)
            for j,l in enumerate(g):
                s.seek(l*2352);a[j]=np.frombuffer(s.read(2352),np.uint8);a[j,24:2072]=np.frombuffer(W[l],np.uint8)
            assert not (a[:,18]&0x20).any()
            eccn.fix(a)
            for j,l in enumerate(g): f.seek(l*2352);f.write(a[j].tobytes())
    f.close();open(st,'w').write(' '.join(map(str,L)))
    open(dst[:-4]+'.cue','w',newline='\r\n').write(open(src[:-4]+'.cue').read().replace('(Japan)','(Korean)'))
    print('완료',len(L),'섹터')
if __name__=='__main__': main()
