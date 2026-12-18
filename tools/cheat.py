"""PINE 치트: scen N(뉴 게임 전에 시나리오 N부터), w 주소 값, r 주소 [개수]"""
import sys,struct,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import pine
p=pine.P();GP=0x1e7470
def w32(a,v): p.write(a,struct.pack('<I',v&0xffffffff))
def r32(a): return struct.unpack('<i',p.read(a,8)[:4])[0]
if __name__=='__main__':
    c=sys.argv[1]
    if c=='scen': w32(0x163d38,0x24030000|int(sys.argv[2])-1);w32(0x163d40,0xaf838480);print(hex(r32(0x163d38)))
    elif c=='w': w32(int(sys.argv[2],16),int(sys.argv[3],0))
    elif c=='r':
        a=int(sys.argv[2],16)
        for i in range(int(sys.argv[3]) if len(sys.argv)>3 else 1): print(hex(a+4*i),r32(a+4*i),hex(r32(a+4*i)&0xffffffff))
    elif c in('win','lose','gold'):
        f=r32(GP-0x7e50);b=r32(GP-0x7e74)+0xc00 if f else r32(GP-0x7e88)
        if c=='gold': w32(b+44+0x14,90000)
        else: p.write(b+44+0x23,bytes([1 if c=='win' else 2]))
