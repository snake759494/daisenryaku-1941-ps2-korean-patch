"""MODE2 Form1 EDC/ECC 묶음 계산 (넘파이)"""
import numpy as np
from eccedc import _f,_b,_e,_P,_Q
_E=np.array(_e,np.uint32)
def _c(w,idx):
    a=np.zeros((w.shape[0],idx.shape[0]),np.uint8);b=a.copy()
    for q in range(idx.shape[1]):
        t=w[:,idx[:,q]];a^=t;b^=t;a=_f[a]
    a=_b[_f[a]^b];return np.concatenate([a,a^b],1)
def fix(s):
    """s: (N,2352) uint8 → 제자리 수정"""
    x=np.zeros(len(s),np.uint32)
    for i in range(16,2072): x=_E[(x^s[:,i])&255]^(x>>8)
    s[:,2072:2076]=x.astype('<u4').view(np.uint8).reshape(-1,4)
    w=np.zeros((len(s),2340),np.uint8);w[:,4:]=s[:,16:]
    p=_c(w,_P);w[:,2064:2236]=p;s[:,2076:2248]=p;s[:,2248:2352]=_c(w,_Q)
    return s
