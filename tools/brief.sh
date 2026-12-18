cd /d/ps2/대전략1941역전의태평양; export PYTHONUTF8=1
for n in $(seq 2 30); do
python tools/emu.py stop; timeout 60 python tools/emu.py boot2 "Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin" 9
timeout 60 python tools/emu.py go work/sh/q%02d.png "w9 start w1 start w2 o w2"
python tools/cheat.py w 1df8f0 $((n-1))
bash tools/nav.sh q "start w1 o w30 o w13 #" 440 "" 1
cp work/sh/q01.png work/sh/br$(printf %02d $n)_0.png
python tools/cheat.py r 1df8f0 >> work/brief.log
done
python tools/emu.py stop
