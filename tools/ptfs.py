"""PTFS.PT/PB 아카이브 읽기/풀기"""
import struct,os,sys
class PT:
    def __init__(s,ptpath):
        d=s.d=bytearray(open(ptpath,'rb').read()); n,=struct.unpack('<I',d[16:20]); s.base=20
        nm=20+n+8
        def name(o): e=d.index(b'\0',nm+o); return d[nm+o:e].decode('ascii')
        s.E=[struct.unpack('<6I',d[20+i*24:44+i*24]) for i in range(n//24)]
        s.files={}
        for i,(o,fl,par,a,b,z) in enumerate(s.E):
            par&=0xffff
            if fl&2 or i==0: continue
            p=name(o); q=par; g=0
            while q and q<len(s.E) and g<9: p=name(s.E[q][0])+'/'+p; q=s.E[q][2]&0xffff; g+=1
            s.files[p]=(i,a,b,z)
if __name__=='__main__':
    t=PT(sys.argv[1]); pb=open(sys.argv[2],'rb')
    for p,(i,a,b,z) in sorted(t.files.items(),key=lambda x:x[1][1]):
        pb.seek(a*2048); q=os.path.join(sys.argv[3],p); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(pb.read(z)); print(p,a,b,z,(b-a+1)*2048-z)
