"""PINE 기반 백그라운드 패드 입력: scePadRead(0x11b048) 끝에 훅을 걸어 0xF0100 의 마스크(active-high)를 버튼에 합성."""
import struct,time,sys,os
sys.path.insert(0,os.path.dirname(__file__));import pine
CAVE=0xF0000;INJ=0xF0100
BTN=dict(select=0,sel=0,l3=1,r3=2,start=3,up=4,right=5,down=6,left=7,l2=8,r2=9,l1=10,r1=11,tri=12,o=13,x=14,sq=15)
def J(a): return (2<<26)|((a>>2)&0x3ffffff)
def install(p=None):
    p=p or pine.P()
    code=[0x8e020060,   # lw v0,0x60(s0)
      0x3c08000f,0x95090100,0x962a0002,0x01204827,0x01495024,0xa62a0002,  # rdata+2 &= ~mask
      J(0x11b0b4),0]
    p.write(CAVE,b''.join(struct.pack('<I',c) for c in code))
    p.write(INJ,b'\0\0\0\0')
    p.write(0x11b0ac,struct.pack('<I',J(CAVE)))
def set_mask(m,p=None):
    (p or pine.P()).write(INJ,struct.pack('<H',m))
def press(names,hold=0.12,gap=0.25,p=None):
    p=p or pine.P();m=0
    for n in names.split('+'): m|=1<<BTN[n]
    set_mask(m,p);time.sleep(hold);set_mask(0,p);time.sleep(gap)
def seq(s,gap=0.35):
    p=pine.P()
    for k in s.split():
        if k[0]=='w' and k[1:2].isdigit(): time.sleep(float(k[1:]));continue
        press(k.strip('~'),hold=0.035 if k[0]=='~' else 0.12,gap=gap,p=p)
if __name__=='__main__':
    if sys.argv[1]=='install': install()
    else: seq(' '.join(sys.argv[1:]))
