# 재빌드

준비물: Python 3(numpy, Pillow, opencv-python, imageio-ffmpeg), 원본 BIN/CUE, 서울한강체·나눔스퀘어네오·갈무리 글꼴, xdelta3. 저장소 최상위에 원본 BIN 과 글꼴을 둔다.

```powershell
$env:PYTHONUTF8=1
# 1. 원본 BIN 에서 work/org(실행 파일), work/fs(PTFS 파일), work/img(그림)를 추출 (tools/cdbin.py, tools/ptfs.py, tools/gfx.py)
python tools/movie.py                 # 오프닝·뉴 게임·스태프롤 자막 영상
python tools/elfx.py > work/elf_src.tsv  # 실행 파일 문자열 목록
python tools/build.py                 # (Korean).bin 생성
python tools/mkiso.py                 # (Korean).iso 생성 (실기 로더용)
xdelta3 -e -1 -S none -B 536870912 -f -s 'Daisenryaku 1941 - Gyakuten no Taiheiyou (Japan).bin' 'Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).bin' Daisenryaku_1941_KO_v1.1.xdelta
xdelta3 -e -1 -S none -B 536870912 -f -s 'Daisenryaku 1941 - Gyakuten no Taiheiyou (Japan).bin' 'Daisenryaku 1941 - Gyakuten no Taiheiyou (Korean).iso' Daisenryaku_1941_KO_v1.1_ISO.xdelta
```

빌드 로그에 「이동」이 나오면 안 된다(오프닝 영상 데이터가 원래 자리를 넘으면 부팅이 멈춘다). 원문 대조 자료는 일본어 원문이 들어 있어 저장소에 넣지 않았다. 이 저장소만으로는 바로 빌드되지 않으며, 제작 방법을 살펴보기 위한 자료다.

`trans/map.txt`, `trans/terrain.txt`는 원래 `일본어 원문=한국어` 형식이지만 공개본에서는 일본어 원문을 빼고 한국어 번역만 남겼다.
