"""MODE2 Form1 섹터 EDC/ECC 재계산"""
import numpy as np,struct
_f=np.zeros(256,np.uint8);_b=np.zeros(256,np.uint8);_e=[0]*256
for i in range(256):
    j=((i<<1)^(0x11d if i&0x80 else 0))&0xff; _f[i]=j; _b[i^j]=i
    x=i
    for _ in range(8): x=(x>>1)^(0xd8018001 if x&1 else 0)
    _e[i]=x
def edc(b):
    x=0
    for c in b: x=_e[(x^c)&255]^(x>>8)
    return x
def _ecc(src,maj,mnr,mul,inc):
    # src: 주소 4바이트(0) + 데이터
    n=maj*mnr; idx=np.empty((maj,mnr),np.int64)
    for m in range(maj):
        k=(m>>1)*mul+(m&1)
        for q in range(mnr):
            idx[m,q]=k; k+=inc
            if k>=n:k-=n
    return idx
_P=_ecc(0,86,24,2,86); _Q=_ecc(0,52,43,86,88)
def _calc(s,idx):
    a=np.zeros(idx.shape[0],np.uint8); b=np.zeros_like(a)
    for q in range(idx.shape[1]):
        t=s[idx[:,q]]; a^=t; b^=t; a=_f[a]
    a=_b[_f[a]^b]; return np.concatenate([a,a^b])
def fix(sec):
    """sec: 2352바이트(서브헤더 포함) -> EDC/ECC 채운 섹터"""
    s=bytearray(sec); assert not s[18]&0x20
    s[2072:2076]=struct.pack('<I',edc(s[16:2072]))
    w=np.zeros(2352-12,np.uint8); w[4:]=np.frombuffer(bytes(s[16:]),np.uint8)
    p=_calc(w,_P); w[2064:2064+172]=p; q=_calc(w,_Q); w[2236:2236+104]=q
    s[2076:2076+172]=p.tobytes(); s[2248:2352]=q.tobytes()
    return bytes(s)
