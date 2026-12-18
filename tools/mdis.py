"""MIPS R5900 디스어셈블/참조 검색: dis.py d ADDR N | x ADDR | f ADDR(함수 전체)"""
import sys,struct,os
from capstone import *
e=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work/org/SLPS_202.28'),'rb').read()
V=0xfff80
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS64|CS_MODE_LITTLE_ENDIAN); md.skipdata=True
def s(a):
    o=a-V
    if 0xbb000<o<len(e):
        b=e[o:o+50].split(b'\0')[0]
        try:
            t=b.decode('cp932')
            if len(b)>2 and t.isprintable(): return t
        except: pass
    return ''
def dis(a,n):
    hi={}
    out=[]
    for i in range(n):
        o=a-V+i*4; w,=struct.unpack('<I',e[o:o+4]); L=list(md.disasm(e[o:o+4],a+i*4))
        t=(L[0].mnemonic+' '+L[0].op_str) if L else '??'
        op=w>>26; rs=w>>21&31; rt=w>>16&31; im=w&0xffff; si=im-65536*(im>>15)
        c=''
        if op==15: hi[rt]=im<<16
        elif op in(9,13,35,43,32,36,33,37,49,57,40,41) and rs in hi:
            ad=hi[rs]+si; c=f'; {ad:x} {s(ad)}'
            if op==9: hi[rt]=ad
            elif op<40: hi.pop(rt,None)
        out.append(f'{a+i*4:x}: {w:08x} {t}{c}')
    return out
def funcend(a):
    while struct.unpack('<I',e[a-V:a-V+4])[0]!=0x03e00008: a+=4
    return a+8
def xref(t):
    r=[]; hi={}
    for a in range(0x100000,0x1bb000,4):
        w,=struct.unpack('<I',e[a-V:a-V+4]); op=w>>26
        if op==15: hi[w>>16&31]=((w&0xffff)<<16,a)
        elif op in(9,35,43,32,36,33,37,49,57,40,41):
            rs=w>>21&31;im=w&0xffff;im-=65536*(im>>15)
            if rs in hi and a-hi[rs][1]<200 and hi[rs][0]+im==t: r.append(a)
        elif op==3 and (w&0x3ffffff)*4==t: r.append(a)
    for o in range(0xbb000,len(e)-3,4):
        if e[o:o+4]==struct.pack('<I',t): r.append(-(o+V))
    return r
if __name__=='__main__':
    c=sys.argv[1]; a=int(sys.argv[2],16)
    if c=='x': print([hex(x) for x in xref(a)])
    elif c=='d': print('\n'.join(dis(a,int(sys.argv[3]))))
    elif c=='f': print('\n'.join(dis(a,(funcend(a)-a)//4)))
