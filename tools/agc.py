"""AGC(GRHC) 조각 그림: 16x16 4bpp 조각 + 조각별 16색 팔레트 + 배치표"""
import struct,numpy as np
from PIL import Image
class AGC:
    def __init__(s,d):
        s.d=d=bytearray(d);q=d.find(b'GRHC')if d.find(b'GRHC')>=0 else d.find(bytes.fromhex('47524843'))
        q=0x60;s.n,s.blank=struct.unpack('<2H',d[q+18:q+22]) if 0 else struct.unpack('<2H',d[q+0x12:q+0x16])
        s.map=0x74;s.chip=list(struct.unpack('<%dH'%s.n,d[0x74:0x74+2*s.n]))
        e=0x74+2*s.n;nm=d.find(b'from_ozeki',e);s.W,s.H=[(w,h) for w,h in [struct.unpack('<4H',d[o:o+8])[0::2] for o in range(nm-0x50,nm,4)] if w==256][0]
        s.px=nm+0x40;s.np=s.W*s.H//2;s.cl=s.px+s.np;s.fr=d.find(b'NRCS',s.cl);s.fr=s.fr if s.fr>0 else d.find(b'NRSC',s.cl)
        s.nt=(s.fr-s.cl)//64
        n,=struct.unpack('<H',d[s.fr+8:s.fr+10]);s.F=[];s.O=[];o=s.fr+16
        for i in range(n):
            z,w,h,x,y,pw,ph=struct.unpack('<7H',d[o:o+14]);s.O.append(o);s.F.append((w,h,x,y,pw,ph,list(struct.unpack('<%dH'%(w*h),d[o+14:o+14+2*w*h]))));o+=-(-(14+2*w*h)//16)*16
        s.end=o
    def tile(s,t):
        a=np.zeros((16,16),int)
        for y in range(16):
            o=s.px+((t//(s.W//16))*16+y)*s.W//2+(t%(s.W//16))*8;b=np.frombuffer(bytes(s.d[o:o+8]),'u1');a[y]=np.stack([b&15,b>>4],1).ravel()
        return a
    def pal(s,t): return np.frombuffer(bytes(s.d[s.cl+64*t:s.cl+64*t+64]),'u1').reshape(16,4).astype(float)
    def frame(s,i):
        w,h,x,y,pw,ph,T=s.F[i];o=np.zeros((h*16,w*16,4))
        for k,c in enumerate(T):
            if c>=s.n: continue
            t=s.chip[c];
            if c==0: continue
            o[k%h*16:k%h*16+16,k//h*16:k//h*16+16]=s.pal(t)[s.tile(c)]
        o[...,3]=np.minimum(o[...,3]*255/128,255);return o
    def put(s,E):
        """E={프레임: (고친 그림, 원본 그림)} → 새 파일. 안 쓰게 된 조각·팔레트 자리에 새 조각을 넣는다"""
        new={};U=set()
        for i,(w,h,x,y,pw,ph,T) in enumerate(s.F):
            for k,c in enumerate(T):
                q=None
                if i in E and 0<c<s.n:
                    a,o=(v[k%h*16:k%h*16+16,k//h*16:k//h*16+16] for v in E[i])
                    if np.abs(a-o).max()>1: q=np.round(a).astype('u1').tobytes()
                if q: new.setdefault(q,[]).append((i,k))
                else: U.add(c)
        free=[c for c in range(1,s.n) if c not in U and c!=s.blank];up={s.chip[c] for c in U if c<s.n}
        fp=[t for t in range(s.nt) if t not in up];print('새 조각',len(new),'빈 조각',len(free),'빈 팔레트',len(fp))
        while len(new)>min(len(free),len(fp)):               # 모자라면 가장 비슷한 두 조각을 합침
            K=list(new);V=np.array([np.frombuffer(q,'u1') for q in K]).astype(float);D=np.array([((V-v)**2).mean(1) for v in V])
            np.fill_diagonal(D,1e9);i,j=np.unravel_index(D.argmin(),D.shape);print('  합침',round(D[i,j],1));new[K[i]]+=new.pop(K[j])
        assert len(new)<=min(len(free),len(fp))
        for q,us in new.items():
            c=free.pop(0);t=fp.pop(0);v=np.frombuffer(q,'u1').reshape(-1,4).astype(float);v[v[:,3]==0]=0
            u=np.unique(v,axis=0)
            if len(u)>16:
                K=v[[0]]
                while len(K)<16: K=np.vstack([K,v[((v[:,None]-K[None])**2).sum(2).min(1).argmax()]])
                for _ in range(15):
                    l=((v[:,None]-K[None])**2).sum(2).argmin(1);K=np.array([v[l==j].mean(0) if (l==j).any() else K[j] for j in range(16)])
            else: K=np.vstack([u,np.zeros((16-len(u),4))])
            l=((v[:,None]-K[None])**2).sum(2).argmin(1).reshape(16,16);K=K.copy();K[:,3]=np.round(K[:,3]*128/255)
            s.d[s.cl+64*t:s.cl+64*t+64]=np.round(K).astype('u1').tobytes();b=(l[:,0::2]|l[:,1::2]<<4).astype('u1')
            for y in range(16):
                o=s.px+((c//(s.W//16))*16+y)*s.W//2+(c%(s.W//16))*8;s.d[o:o+8]=b[y].tobytes()
            s.chip[c]=t;struct.pack_into('<H',s.d,s.map+2*c,t)
            for i,k in us: s.F[i][6][k]=c;struct.pack_into('<H',s.d,s.O[i]+14+2*k,c)
        return bytes(s.d)
if __name__=='__main__':
    import sys
    a=AGC(open(sys.argv[1],'rb').read());print(a.n,a.blank,a.W,a.H,hex(a.px),hex(a.cl),hex(a.fr),a.nt,len(a.F),hex(a.end),hex(len(a.d)))
    x=y=m=0;s=Image.new('RGB',(1300,1400),(110,110,110))
    for i,f in enumerate(a.F):
        print(i,f[:6],end=' ');im=Image.fromarray(a.frame(i).astype('u1'),'RGBA')
        if x+im.width>1300:x=0;y+=m;m=0
        s.paste(im,(x,y),im);x+=im.width+4;m=max(m,im.height)
    s.save('work/s.png')
