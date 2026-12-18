cd /d/ps2/대전략1941역전의태평양; export PYTHONUTF8=1
if [ "$4" = boot ]; then timeout 60 python tools/emu.py boot2 "Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin" 9; fi
rm -f work/sh/$1[0-9][0-9].png
timeout 110 python tools/emu.py go work/sh/$1%02d.png "$2"
python tools/shots.py work/s.png $3 ${5:-2} work/sh/$1[0-9][0-9].png
