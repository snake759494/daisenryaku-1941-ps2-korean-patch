"""결과 화면 훑기: tour.py win|lose 시작 끝 접두어  (브리핑 상태에서 시작)"""
import sys,os,time;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pine,pad,emu,cheat as c
k,a,b,pre=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];GP=c.GP
for n in range(a,b+1):
    f=c.r32(GP-0x7e50);t=c.r32(GP-0x7e74)+0xc00 if f else c.r32(GP-0x7e88)
    c.w32(0x1df8f0,n-1);c.p.write(t+44+0x23,bytes([1 if k=='win' else 2]));c.w32(0x1df8ec,4);j=0
    c.p.k.close()
    for i,x in enumerate(('w8 # o w5 # o w7 # o w3 o w12 #' if k=='win' else 'w8 # o w6 # o w4 # o w3 #').split('#')):
        if i: emu.pshot('work/sh/%s%02d_%d.png'%(pre,n,i-1))
        if x.strip(): pad.seq(x)
    c.p=pine.P();print(n,c.r32(0x1df8ec),c.r32(0x1df8f0),flush=True)
