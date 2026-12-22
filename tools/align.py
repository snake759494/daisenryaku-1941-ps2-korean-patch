"""묶음(AGP/PCK) 항목 시작 위치와 RTXT 레코드 정렬이 원본과 같은지 검사: python tools/align.py"""
import sys,struct;sys.path.insert(0,'tools');import cdbin,ptfs,ag
def bundles():
    J=cdbin.CD();K=cdbin.CD(cdbin.src().replace('(Japan)','(Korean)'))
    g=lambda c,n:c.read(*c.files[n][:2])
    import tempfile,os
    T=[]
    for c in(J,K):
        p=tempfile.mktemp();open(p,'wb').write(g(c,'PTFS.PT'));T.append(ptfs.PT(p).files);os.remove(p)
    for n in T[0]:
        (i,a,b,z),(_,a2,b2,z2)=T[0][n],T[1][n]
        if not n.startswith('graphic/'):continue
        x=J.read(J.files['PTFS.PB'][0]+a,z);y=K.read(K.files['PTFS.PB'][0]+a2,z2)
        if x!=y:yield n,x,y
if __name__=='__main__':
    tot=0
    for n,x,y in bundles():
        if x[:4]==b'NSRV' or n.endswith('.agc'):
            r=[(q[4]%16,) for q in ag.recs(y)] if x[:4]==b'NSRV' else []
            print(n,len(x),len(y),'NSRV' if r else 'agc','rec%16',set(r),{(q[4]%16,) for q in ag.recs(x)} if r else '');continue
        al,t,r=ag.agp(x);al2,t2,r2=ag.agp(y)
        P=[(p%16,q%16,p%4,q%4,v>>31) for (p,_),(q,_),v in zip(r,r2,t)]
        bad=[p for p in P if p[0]!=p[1]];tot+=len(bad)
        print(n,len(x),len(y),'al',al,al2,'항목',len(r),'정렬 다름',len(bad),'원본%16',sorted({p[0] for p in P}),'새%16',sorted({p[1] for p in P}),'압축',sorted({p[4] for p in P}),'무압축 다름',sum(p[4]==0 for p in bad),'해제 동일크기',sum(len(a[1])==len(b[1]) for a,b in zip(r,r2)))
    print('어긋난 항목',tot)
