"""MODE2/2352 BIN → 2048바이트 ISO (OPL 등 실기 로더용): python tools/mkiso.py [입력.bin 출력.iso]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def conv(a,b):
    import numpy as np
    x=np.memmap(a,np.uint8,'r').reshape(-1,2352)
    with open(b,'wb') as f:
        for i in range(0,len(x),8000): f.write(x[i:i+8000,24:2072].tobytes())
if __name__=='__main__':
    if len(sys.argv)>2: conv(*sys.argv[1:3])
    else:
        import cdbin;k=cdbin.src().replace('(Japan)','(Korean)');conv(k,k[:-4]+'.iso')
