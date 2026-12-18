"""캡처 이어붙이기: shots.py 출력 폭 열수 파일..."""
import sys
from PIL import Image
o,w,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(f).convert('RGB') for f in sys.argv[4:]]
I=[i.resize((w,w*3//4)) for i in I]; s=Image.new('RGB',(w*n,-(-len(I)//n)*w*3//4))
for k,i in enumerate(I): s.paste(i,(k%n*w,k//n*w*3//4))
s.save(o)
