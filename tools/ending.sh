# bash tools/ending.sh 번호(31~36): 부팅→브리핑→작전 성공→엔딩
cd /d/ps2/대전략1941역전의태평양; export PYTHONUTF8=1
python tools/emu.py stop; timeout 60 python tools/emu.py boot2 "Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin" 9
timeout 100 python tools/emu.py go work/sh/q%02d.png "w9 start w1 start w2 o w2 start w1 o w30 o w7 o w2"
python - $1 <<'P'
import sys,os;sys.path.insert(0,'tools')
import cheat as c
n=int(sys.argv[1]);GP=c.GP
for i in range(30): c.p.write(0x1c2770+12*i,n.to_bytes(4,'little')*2)
f=c.r32(GP-0x7e50);t=c.r32(GP-0x7e74)+0xc00 if f else c.r32(GP-0x7e88)
c.p.write(t+44+0x23,b'\1');c.w32(0x1df8ec,4)
P
timeout 100 python tools/emu.py go work/sh/q%02d.png "w8 o w5 o w4 o w2 # w3 # w3 # w4 # o w8 # o w8 #"
