"""원본/한글 글자 자리 비교: 바뀐 묶음마다 원본 잉크 상자와 한글 잉크 상자를 재어 표로, 나란히 보기 그림도 만듦"""
import sys,os,glob,numpy as np,cv2;sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
import gfx
def ink(a,b):
    """바뀐 영역 묶음별 (원본상자, 한글상자)"""
    d=(np.abs(a.astype(int)-b).max(2)>12).astype('u1')
    g=cv2.dilate(d,np.ones((5,17),'u1'));n,lb,sc,_=cv2.connectedComponentsWithStats(g);R=[]
    for i in range(1,n):
        m=(lb==i)&(d>0);ys,xs=np.where(m)
        if len(ys)<25: continue
        x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1;o=[]
        ga,gb=gfx.gray(a.astype(float)).astype(int),gfx.gray(b.astype(float)).astype(int)
        A=ga[y0:y1,x0:x1];B=gb[y0:y1,x0:x1];bg=np.median(np.concatenate([A[[0,-1]].ravel(),A[:,[0,-1]].ravel()]))
        for G in(A,B):
            t=np.abs(G-bg)>45;t&=True;yy,xx=np.where(t)
            o.append((x0+xx.min(),y0+yy.min(),x0+xx.max()+1,y0+yy.max()+1) if len(yy)>5 else None)
        R.append(((x0,y0,x1,y1),o[0],o[1]))
    return R
if __name__=='__main__':
    P=[]
    for q in sorted(glob.glob('work/kimg/**/*.png',recursive=True)):
        q=q.replace('\\','/');o=q.replace('kimg','img')
        if '.agc' in q:
            import agc
            f=q.split('/')[2];A=agc.AGC(open('work/fs/graphic/'+f.replace('_','/',1),'rb').read());a=A.frame(int(q[-6:-4])).astype('u1')
        elif os.path.exists(o): a=np.array(Image.open(o).convert('RGBA'))
        else: print('없음',o);continue
        b=np.array(Image.open(q).convert('RGBA'))
        R=ink(a,b);P.append((q[10:],a,b,R))
        for bx,u,v in R:
            if u and v:
                w0,h0,w1,h1=u[2]-u[0],u[3]-u[1],v[2]-v[0],v[3]-v[1];cx=(v[0]+v[2]-u[0]-u[2])/2;cy=(v[1]+v[3]-u[1]-u[3])/2
                if abs(cy)>1.5 or abs(cx)>4 or abs(h1-h0)>3: print(q[10:],bx,'원',(w0,h0),'한',(w1,h1),'어긋남 %.1f,%.1f'%(cx,cy))
    x=y=m=pg=0;W=1500;H=1150
    new=lambda:Image.new('RGB',(W,H),(120,90,110));s=new();n=0;seen=set()
    for q,a,b,R in P:
        h=b.tobytes()
        if h in seen: continue
        seen.add(h)
        ys,xs=np.where(np.abs(a.astype(int)-b).max(2)>12)
        if not len(ys): continue
        X0,X1,Y0,Y1=max(xs.min()-6,0),min(xs.max()+7,a.shape[1]),max(ys.min()-4,0),min(ys.max()+5,a.shape[0])
        A,B=(Image.fromarray(v[Y0:Y1,X0:X1],'RGBA') for v in(a,b));w,hh=A.size
        side=w<360;cw=2*w+4 if side else w;ch=hh if side else 2*hh+2
        if x+cw>W:x=0;y+=m;m=0
        if y+ch+10>H:s.save('work/cmp%02d.png'%pg);pg+=1;s=new();x=y=m=0
        s.paste(A,(x,y+10),A);s.paste(B,(x+w+4,y+10) if side else (x,y+12+hh),B);ImageDraw.Draw(s).text((x,y),q[-26:-4],fill=(255,255,0));x+=cw+8;m=max(m,ch+13)
    s.save('work/cmp%02d.png'%pg);print(pg+1,'장')
