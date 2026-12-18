"""한글 인코더 + 폰트 교체. KS X 1001 완성형 2350자를 JIS 1수준 한자(亜~) 자리에 순서대로 배치."""
import numpy as np,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
def _sj():
    o=[]
    for k in range(16,48):
        for t in range(1,95):
            try:o.append((bytes([k+160,t+160]).decode('euc-jp').encode('cp932'),(k-1)*94+t-1))
            except:pass
    return o
SJ=_sj()                                        # 1수준 한자 2965
KS=[bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)]
MAP={h:SJ[i][0] for i,h in enumerate(KS)}
JIS={h:SJ[i][1] for i,h in enumerate(KS)}
KEEP={'海','駆'}
def enc(s):
    """한글→자리코드, 나머지는 cp932"""
    o=b''
    for c in s.replace('·','・').replace('–','－'):
        if c in MAP:o+=MAP[c]
        else:
            b=c.encode('cp932')
            if len(b)==2 and (0x889f<=(b[0]<<8|b[1])): raise ValueError('한자 %r in %r'%(c,s))
            o+=b
    return o
def idx(b):
    hi,lo=b;c=hi<<8|lo;l=lo-0x40-(lo>=0x7f)
    return (hi-0x81)*188+l+0x100 if c<0x8492 else (hi-0x88)*188+l+0x383
F=lambda n,s:ImageFont.truetype(os.path.join(R,n),s)
BD='NanumSquareNeo-cBd.ttf';EB='NanumSquareNeo-dEb.ttf';RG='NanumSquareNeo-bRg.ttf'
def cover(ch,w,h,font,size,dy=0,ss=4):
    """4배 크게 그려 줄인 덮음값 0~1. 가로는 글꼴 폭 기준 가운데, 세로는 고정 기준선."""
    f=_f(font,round(size*ss));W,H=w*ss,h*ss
    im=Image.new('L',(W,H));d=ImageDraw.Draw(im)
    b=_f(font,round(size*ss)).getbbox('한',anchor='ls');m=(H-(b[3]-b[1]))/2-b[1]+dy*ss
    a=f.getlength(ch);d.text(((W-a)/2,m),ch,font=f,fill=255,anchor='ls')
    return np.asarray(im.resize((w,h),Image.BOX),float)/255
_c={}
def _f(n,s):
    if (n,s) not in _c:_c[n,s]=F(n,s)
    return _c[n,s]
def dil(c,k=3):
    im=Image.fromarray((c*255).astype('u1'));return np.asarray(im.filter(ImageFilter.MaxFilter(k)),float)/255
def blur(c,r):
    return np.asarray(Image.fromarray((c*255).astype('u1')).filter(ImageFilter.GaussianBlur(r)),float)/255
def pal(elf,va):
    p=np.frombuffer(elf,'u1',64,va-0xfff80).reshape(16,4).astype(float);a=p[:,3]/128
    return np.stack([p[:,0]/255*a,a],1)
def near(F,A,P):
    d=(F[...,None]-P[:,0])**2*2+(A[...,None]-P[:,1])**2
    return d.argmin(-1).astype('u1')
def pack(g): g=g.reshape(-1,2);return (g[:,0]|g[:,1]<<4).astype('u1').tobytes()
SPEC={ # 파일: 셀w,h,글꼴,크기,방식,팔레트,헤더
 'fn20x20.bin':(20,20,BD,18.5,'shadow',0x1c9140,16),
 'fn24x24.bin':(24,24,EB,22.5,'plain',0x1c9080,16),
 'fn26x26.bin':(26,26,BD,24,'shadow',0x1c9100,16),
 'dai_font.bin':(24,24,EB,22.5,'inv',0,16),
 'sce20i22.gf':(22,22,BD,20,'line',0x1c9040,0),
 'sce24i26.gf':(26,26,BD,24,'line',0x1c9040,0)}
def glyph(ch,name,elf):
    w,h,fo,sz,mode,pa,_=SPEC[name];return paint(cover(ch,w,h,fo,sz),mode,pa,elf)
def paint(c,mode,pa,elf):
    if mode=='plain': return np.round(c**.85*15).astype('u1')
    if mode=='inv': return (15-np.round(c**.85*15)).astype('u1')
    if mode=='line':
        s=np.clip(blur(dil(c),.6)*1.15,0,1)*.8
    else:
        s=np.zeros_like(c);b=blur(dil(c),.5);s[1:,1:]=b[:-1,:-1];s=s*.34
    c=np.clip(c**.8,0,1)
    return near(c,c+(1-c)*s,pal(elf,pa))
def half(c,name,elf):
    w,h,fo,sz,mode,pa,_=SPEC[name];adv=w if w==24 else w-2;ss=4;f=_f(fo,round(sz*ss));b=f.getbbox(c,anchor='ls');gw=b[2]-b[0]
    r=_f(fo,round(sz*ss)).getbbox('한',anchor='ls');m=(h*ss-(r[3]-r[1]))/2-r[1]
    im=Image.new('L',(gw,h*ss));ImageDraw.Draw(im).text((-b[0],m),c,font=f,fill=255,anchor='ls')
    W=min(gw,round((adv/2-.5)*ss))
    if W!=gw: im=im.resize((W,h*ss),Image.LANCZOS)
    o=Image.new('L',(w*ss,h*ss));o.paste(im,(round((adv/2+.5-(adv/8 if c in '.,' else 0))*ss-W/2),0))
    a=np.asarray(o.resize((w,h),Image.BOX),float)/255
    return paint(a,mode,pa,elf)
def fonts(elf,extra={}):
    """{파일이름: 바이트}. extra={자리코드바이트:(문자,jis)} 추가 자리"""
    out={}
    for n,(w,h,fo,sz,mode,pa,hd) in SPEC.items():
        d=bytearray(open(R+'/work/fs/font/'+n,'rb').read());z=w*h//2
        for ch in KS:
            g=pack(glyph(ch,n,elf));k=JIS[ch] if n[0]=='s' else idx(MAP[ch])
            d[hd+k*z:hd+k*z+z]=g
        if 1:                                             # 반각용 영문·기호를 칸 가운데에 다시 그림
            for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+,-./:;<=>?@[]·':
                z2={'·':'・','-':'－','~':'～'}.get(c) or chr(ord(c)+0xfee0)
                e=z2.encode('cp932');e=z2.encode('euc-jp') if z2!='－' else b'\xa1\xdd'
                k=(e[0]-161)*94+e[1]-161 if n[0]=='s' else idx(z2.encode('cp932'));g=d[hd+k*z:hd+k*z+z]=pack(half(c,n,elf))
                if n[0]!='s' and c!='·': k=ord(c);d[hd+k*z:hd+k*z+z]=g          # 앞쪽 ASCII 칸도 같은 모양
        out['font/'+n]=bytes(d)
    return out
if __name__=='__main__':
    elf=open(R+'/work/org/SLPS_202.28','rb').read()
    t='작전을 개시합니다 확인 예산부대명 뷁령쀍 함대전투기'
    o=Image.new('L',(len(t)*28,260),100);y=4
    for n,(w,h,fo,sz,mode,pa,hd) in SPEC.items():
        raw=open(R+'/work/fs/font/'+n,'rb').read();z=w*h//2
        for row in (0,1):
            for i,ch in enumerate(t if row else '零戦作戦開始部隊資金攻撃確認艦隊大和武蔵東西南北米'):
                if row:
                    if ch not in MAP:continue
                    g=glyph(ch,n,elf)
                else:
                    b=ch.encode('cp932');e=ch.encode('euc-jp');k=(e[0]-161)*94+e[1]-161 if n[0]=='s' else idx(b)
                    q=np.frombuffer(raw,'u1',z,hd+k*z);g=np.stack([q&15,q>>4],1).reshape(h,w)
                P=pal(elf,pa or 0x1c91c0);im=(P[g][...,0]*255+100*(1-P[g][...,1])).clip(0,255)
                o.paste(Image.fromarray(im.astype('u1')),((i+(0 if row else 0))*28,y+row*0 if 0 else y))
            y+=h-2 if n!='fn20x20.bin' else 20
            if y>232:break
        if y>232:break
    o.resize((o.width*2,o.height*2),0).save(R+'/work/s.png')
