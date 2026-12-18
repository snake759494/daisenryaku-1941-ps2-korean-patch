"""MODE2/2352 이미지 읽기: 파일 목록/추출"""
import glob,os,struct,sys
def src(): return [p for p in glob.glob(os.path.join(os.path.dirname(__file__),'..','*.bin')) if '(Japan)' in p][0]
class CD:
    def __init__(s,p=None):
        s.f=open(p or src(),'rb'); s.files={}
        pvd=s.sec(16); s.walk(*struct.unpack('<I4xI',pvd[158:170]),'')
    def raw(s,l): s.f.seek(l*2352); return s.f.read(2352)
    def sec(s,l): return s.raw(l)[24:2072]
    def read(s,l,n):
        o=bytearray()
        s.f.seek(l*2352)
        c=(n+2047)//2048
        d=s.f.read(c*2352)
        for i in range(c): o+=d[i*2352+24:i*2352+2072]
        return bytes(o[:n])
    def walk(s,l,n,pre):
        d=s.read(l,n);p=0
        while p<n:
            L=d[p]
            if L==0: p=(p//2048+1)*2048; continue
            e,=struct.unpack('<I',d[p+2:p+6]); z,=struct.unpack('<I',d[p+10:p+14]); nm=d[p+33:p+33+d[p+32]]
            if nm not in(b'\0',b'\1'):
                nm=pre+nm.decode().split(';')[0]
                if d[p+25]&2: s.walk(e,z,nm+'/')
                else: s.files[nm]=(e,z,l*2048+p)
            p+=L
if __name__=='__main__':
    c=CD()
    for k,v in c.files.items(): print(k,v[0],v[1], hex(c.raw(v[0])[18]))
    if len(sys.argv)>1:
        for k,v in c.files.items():
            q=os.path.join(sys.argv[1],k); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(c.read(v[0],v[1]))
