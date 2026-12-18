cd /d/ps2/대전략1941역전의태평양; export PYTHONUTF8=1
run(){ # win|lose 시작 끝 접두어
python tools/emu.py stop; timeout 60 python tools/emu.py boot2 "Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin" 9
timeout 100 python tools/emu.py go work/sh/q%02d.png "w9 start w1 start w2 o w2 start w1 o w30 o w7 o w2"
timeout 300 python tools/tour.py $1 $2 $3 $4; }
for a in 1 6 11 16 21 26; do run win $a $((a+4)) w; done
for a in 1 6 11 16 21 26; do run lose $a $((a+4)) l; done
python tools/emu.py stop
