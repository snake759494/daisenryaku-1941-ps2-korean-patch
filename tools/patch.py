"""글자 출력 함수(0x165450) 패치: 한글·영문이 섞인 줄에서는 반각 문자를 반 칸 폭으로 출력"""
import struct
V=0xfff80;CAVE=0x1da360                # 쓰이지 않는 PC판 설명문(파일 0xda3e0~) 자리
R={n:i for i,n in enumerate('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split())}
class A:
    def __init__(s,o): s.o=o;s.w=[];s.L={};s.F=[]
    def l(s,n): s.L[n]=s.o+4*len(s.w)
    def i(s,op,rs,rt,im): s.w.append(op<<26|R[rs]<<21|R[rt]<<16|(im&0xffff))
    def r(s,fn,rd,rs,rt,sh=0): s.w.append(R[rs]<<21|R[rt]<<16|R[rd]<<11|sh<<6|fn)
    def lui(s,rt,v): s.i(15,'zero',rt,v)
    def addiu(s,rt,rs,v): s.i(9,rs,rt,v)
    def lbu(s,rt,o,b): s.i(36,b,rt,o)
    def lb(s,rt,o,b): s.i(32,b,rt,o)
    def lhu(s,rt,o,b): s.i(37,b,rt,o)
    def lw(s,rt,o,b): s.i(35,b,rt,o)
    def sw(s,rt,o,b): s.i(43,b,rt,o)
    def sb(s,rt,o,b): s.i(40,b,rt,o)
    def sltiu(s,rt,rs,v): s.i(11,rs,rt,v)
    def beq(s,a,b,n): s.F.append((len(s.w),n));s.i(4,a,b,0);s.nop()
    def bne(s,a,b,n): s.F.append((len(s.w),n));s.i(5,a,b,0);s.nop()
    def j(s,a): s.w.append(2<<26|(a>>2)&0x3ffffff);s.nop()
    def jr(s): s.w.append(R['ra']<<21|8);s.nop()
    def nop(s): s.w.append(0)
    def out(s):
        for k,n in s.F: s.w[k]|=((s.L[n]-(s.o+4*k+4))>>2)&0xffff
        return b''.join(struct.pack('<I',x) for x in s.w)
NAR=' !"#$%&\'()*+,-./:;<=>?@[]_'
SPACE=0x81ad                           # 빈 글리프 자리(반각 공백 전용)
def apply(b):
    T=0x1c9440-V                       # ASCII→전각 변환표
    b[T+0x20*2:T+0x20*2+2]=bytes([SPACE>>8,SPACE&255])
    bm=bytearray(32)
    for c in NAR:
        hi,lo=b[T+ord(c)*2:T+ord(c)*2+2]
        if hi==0x81: bm[lo>>3]|=1<<(lo&7)
    bm[0x45>>3]|=1<<5                  # 가운뎃점
    DATA=CAVE;FLAG=DATA+32;NARR=DATA+33;code=CAVE+64
    hi=lambda a:(a+0x8000)>>16
    a=A(code)
    # ── 줄 검사: a0=문자열
    fa=a.o
    a.addiu('t0','a0',0);a.addiu('t2','zero',0)
    a.l('lp');a.lbu('t1',0,'t0');a.beq('t1','zero','end')
    a.addiu('t3','zero',0xff);a.beq('t1','t3','esc')
    a.addiu('t3','zero',0x0a);a.beq('t1','t3','nl')
    a.sltiu('t3','t1',0x88);a.beq('t3','zero','yes')
    a.addiu('t3','zero',0x82);a.bne('t1','t3','nx')
    a.lbu('t1',1,'t0');a.addiu('t1','t1',-0x60);a.sltiu('t3','t1',0x3b);a.bne('t3','zero','yes')
    a.l('nx');a.addiu('t0','t0',2);a.beq('zero','zero','lp')
    a.l('nl');a.addiu('t0','t0',1);a.beq('zero','zero','lp')
    a.l('esc');a.lb('t1',1,'t0');a.r(0x21,'t0','t0','t1');a.beq('zero','zero','lp')
    a.l('yes');a.addiu('t2','zero',1)
    a.l('end');a.lui('t0',hi(FLAG));a.lbu('t1',FLAG+2-(hi(FLAG)<<16),'t0');a.beq('t1','zero','set');a.addiu('t2','zero',0);a.sb('zero',FLAG+2-(hi(FLAG)<<16),'t0')
    a.l('set');a.sb('t2',FLAG-(hi(FLAG)<<16),'t0');a.j(0x166150)
    # ── 글자 시작: s5=글자 위치
    fb=a.o+4*len(a.w)
    a.lui('t0',hi(DATA));a.addiu('t0','t0',DATA-(hi(DATA)<<16))
    a.sb('zero',33,'t0');a.lui('at',0x20);a.lbu('a2',0x6e30,'at')
    a.lbu('t1',32,'t0');a.beq('t1','zero','no')
    a.lbu('t1',0,'s5');a.lbu('t2',1,'s5')
    a.addiu('t3','zero',0x82);a.beq('t1','t3','h82')
    a.addiu('t3','zero',0x81);a.bne('t1','t3','no')
    a.r(2,'t3','zero','t2',3);a.r(0x21,'t3','t3','t0');a.lbu('t3',0,'t3')
    a.i(12,'t2','t2',7);a.r(6,'t3','t2','t3');a.i(12,'t3','t3',1);a.beq('t3','zero','no')
    a.beq('zero','zero','nar')
    a.l('h82');a.addiu('t2','t2',-0x4f);a.sltiu('t3','t2',0x4c);a.beq('t3','zero','no')
    a.l('nar');a.addiu('t3','zero',1);a.sb('t3',33,'t0')
    a.r(0,'t1','zero','a2',3);a.r(0x23,'t1','t1','a2');a.r(0,'t1','zero','t1',2)
    a.lui('t2',0x1d);a.r(0x21,'t1','t1','t2');a.lhu('t1',-0x6d00+4,'t1')
    a.r(2,'t1','zero','t1',2);a.addiu('t1','t1',-2);a.lw('t2',0x6e48,'at');a.r(0x23,'t2','t2','t1');a.sw('t2',0x6e48,'at')
    a.l('no');a.jr()
    # ── 전진: a0=폭, v1=자간, v0=x
    fc=a.o+4*len(a.w)
    a.lui('t0',hi(NARR));a.lbu('t0',NARR-(hi(NARR)<<16),'t0');a.beq('t0','zero','full')
    a.r(2,'t1','zero','a0',2);a.addiu('t1','t1',-2);a.r(0x21,'v0','v0','t1');a.r(2,'a0','zero','a0',1)
    a.l('full');a.r(0x21,'v1','a0','v1');a.r(0x21,'v0','v0','v1');a.jr()
    # ── 이름 입력 화면(0x1a3000~0x1a5500)이 부른 출력은 전부 전각: 글자 칸·커서가 24점 간격이므로
    NOH=DATA+34;fd=a.o+4*len(a.w)
    a.lw('t0',0x90,'sp');a.lui('t1',0x1a);a.r(0x23,'t0','t0','t1');a.addiu('t0','t0',-0x3000)
    a.addiu('t1','zero',0x1f48);a.bne('t0','t1','kk');a.addiu('t0','zero',0x7000)        # 병기명 칸은 제외
    a.l('kk');a.sltiu('t0','t0',0x2500);a.lui('t1',hi(NOH));a.sb('t0',NOH-(hi(NOH)<<16),'t1');a.j(0x165450)
    # ── 부대명을 편집 버퍼(전각 8자)로: s1=이름
    fe=a.o+4*len(a.w)
    a.lw('t1',-0x786c,'gp');a.addiu('t1','t1',0x1a18);a.addiu('t0','s1',0);a.addiu('t2','zero',8)
    a.l('ql');a.lbu('t3',0,'t0');a.beq('t3','zero','qe');a.lbu('t4',1,'t0')
    a.sltiu('t5','t3',0x80);a.bne('t5','zero','qa')
    a.addiu('t0','t0',2);a.beq('zero','zero','qp')
    a.l('qa');a.r(0,'t3','zero','t3',1);a.lui('t5',0x1d);a.r(0x21,'t5','t5','t3')
    a.lbu('t3',0x9440-0x10000,'t5');a.lbu('t4',0x9441-0x10000,'t5');a.addiu('t0','t0',1)
    a.l('qp');a.sb('t3',0,'t1');a.sb('t4',1,'t1');a.addiu('t1','t1',2);a.addiu('t2','t2',-1);a.bne('t2','zero','ql')
    a.l('qe');a.j(0x1a4e50)
    # ── 이름 입력 화면의 병기명 칸(144점): 원래 6자로 자르던 것을 실제 폭으로 자름. s1=병기명 → s1=버퍼
    ff=a.o+4*len(a.w);NB=DATA+36
    a.lui('t0',hi(NB));a.addiu('t0','t0',NB-(hi(NB)<<16));a.addiu('t5','t0',0);a.addiu('t2','zero',144)
    a.l('wl');a.lbu('t3',0,'s1');a.beq('t3','zero','we')
    a.sltiu('t4','t3',0x83);a.addiu('t2','t2',-12);a.bne('t4','zero','wn');a.addiu('t2','t2',-12)
    a.l('wn');a.i(10,'t2','t4',0);a.bne('t4','zero','we')
    a.lbu('t4',1,'s1');a.sb('t3',0,'t0');a.sb('t4',1,'t0');a.addiu('t0','t0',2);a.addiu('s1','s1',2);a.beq('zero','zero','wl')
    a.l('we');a.sb('zero',0,'t0');a.addiu('s1','t5',0);a.j(0x1a4f20)
    # ── 글리프 찾기: 숫자·시스템 글꼴(종류≠0)에서는 반각 공백을 원래 공백으로(검은 칸 방지)
    fg=a.o+4*len(a.w)
    a.lbu('t0',0xc,'a0');a.beq('t0','zero','go');a.i(13,'zero','t1',SPACE);a.bne('a1','t1','go');a.i(13,'zero','a1',0x8140)
    a.l('go');a.j(0x1648d0)
    c=a.out();o=CAVE-V;print('글자 패치 끝',hex(o+64+len(c)))
    b[o:o+64]=bytes(bm)+bytes(32);b[o+64:o+64+len(c)]=c
    assert o+64+len(c)<0xdab60
    jal=lambda t:struct.pack('<I',3<<26|(t>>2)&0x3ffffff)
    def chk(a_,w): assert struct.unpack('<I',b[a_-V:a_-V+4])[0]==w,hex(a_)
    chk(0x165488,0x0c059854);chk(0x1654e4,0x3c010020);chk(0x1654e8,0x90266e30);chk(0x165964,0x00831821);chk(0x165968,0x00431021)
    b[0x165488-V:0x16548c-V]=jal(fa)
    b[0x1654e4-V:0x1654ec-V]=jal(fb)+bytes(4)
    b[0x165964-V:0x16596c-V]=jal(fc)+bytes(4)
    for x in(0x165588,0x165e20,0x165e80,0x1661d8): chk(x,0x0c059234);b[x-V:x+4-V]=jal(fg)
    chk(0x195fa8,3<<26|0x165450>>2);b[0x195fa8-V:0x195fac-V]=jal(fd)
    chk(0x1a4e28,0x80430000);b[0x1a4e24-V:0x1a4e2c-V]=struct.pack('<2I',2<<26|(fe>>2),0)
    chk(0x1a4ef4,0x02241021);chk(0x1a4f3c,0x24461b0c)
    b[0x1a4ef4-V:0x1a4efc-V]=struct.pack('<2I',2<<26|(ff>>2),0);b[0x1a4f3c-V:0x1a4f40-V]=struct.pack('<I',9<<26|17<<21|6<<16)
    # 병기명 칸의 글자 스프라이트 6개 → 12개(36바이트씩), 배열을 빈 자리로 옮김
    SP=0xda980+V;assert o+64+len(c)<=0xda980 and 0xda980+12*36<=0xdab60
    for lw,ad,w,cn in((0x1a3fc0,0x1a3fcc,0x24441a34,0x1a3fc4),(0x1a4478,0x1a4480,0x24461a34,0x1a445c),(0x1a4484,0x1a4490,0x24441a34,0x1a4488),(0x1a4f20,0x1a4f38,0x24471a34,0x1a4f2c)):
        chk(lw,0x8f828794);chk(ad,w);assert b[cn-V:cn-V+2]==bytes([6,0]),hex(cn)
        struct.pack_into('<I',b,lw-V,0x3c020000|hi(SP));struct.pack_into('<H',b,ad-V,SP&0xffff);b[cn-V]=12
    name(b)
KEY='가거고구까나너노누니다더도두따라러로루리마머모무미바버보부빠사서소수싸아어오우이자저조주짜차카타파하'
def nxt(v):
    v+=1
    if v&255==0x7f: v+=1
    elif v&255>=0xfd: v=(v&0xff00)+0x140
    return v
def name(b):
    """이름 입력 자판: 한글(첫소리·홀소리 50칸 → 음절 목록), 상용1·2, 영수"""
    import ko
    S=sorted(ko.MAP,key=lambda c:ko.MAP[c]) if 0 else sorted(c for c in ko.MAP if '가'<=c<='힣')
    cd=lambda c:int.from_bytes(ko.MAP[c],'big')
    st=[S.index(min(c for c in S if c>=k)) for k in KEY]+[len(S)]
    assert len(KEY)==50 and st==sorted(st)
    for i in range(50):
        n=st[i+1]-st[i];p=-(-n//75);assert 0<p<7
        v=[cd(S[st[i]+75*k]) for k in range(p)]+[0]*(7-p);struct.pack_into('<7H',b,0x1d1530-V+14*i,*v)
        struct.pack_into('<H',b,0x1d14c0-V+2*i,p)
    v=cd(S[0])
    for c in S: assert cd(c)==v,c;v=nxt(v)
    struct.pack_into('<7H',b,0x1d1530-V+14*50,v,*[0]*6)
    assert struct.unpack('<I',b[0x1a474c-V:0x1a4750-V])[0]==0x24030029
    struct.pack_into('<2I',b,0x1a474c-V,0x10000000|(0x1a49e0-0x1a4750)>>2,0)      # 뒤에 덧붙는 2수준 한자 제거
    R0=[KEY[5*i:5*i+5]+(KEY[30+5*i:35+5*i] if i<4 else '　'*5)+'　'*5 for i in range(6)]
    R1=['제일이삼사오육칠팔구십백천만영','함대항공전투폭격뇌수상정찰기형','보병포차고중경장갑구축순양잠수','독립특별근위선봉돌격유격결사호','동서남북좌우상하전후본육해공군','소분중연사단여편견지휘본부반조']
    R2=['강산천하태백두금은동청적흑황룡','호랑이곰매독수리늑대번개천둥불','바람구름하늘별달해꽃눈비얼음빛','용감무쌍불패필승충성정의자유희','김이박최정강조윤장임한오서신권','아야마토시로카네나가사키히무쿠']
    for i,r in enumerate(R0+R1+R2):
        e=b''.join(ko.MAP[c] if c in ko.MAP else c.encode('cp932') for c in r);assert len(e)==30,(r,len(e));b[0xded00+32*i:0xded00+32*i+30]=e
    b[0xdefe0:0xdefe0+30]='．，・！？～「」＆％＋＝＊★☆'.encode('cp932')
