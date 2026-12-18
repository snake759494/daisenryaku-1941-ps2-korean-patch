import re,os,sys
pat=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\r\n\t\x1b]|[\xa1-\xdf]){2,}')
def jp(c): return 'ぁ'<=c<='ヶ' or '一'<=c<='鿿'
def scan(b):
    for m in pat.finditer(b):
        x=m.group()
        if not re.search(rb'[\x82-\x9f]',x): continue
        try:s=x.decode('cp932')
        except: continue
        n=sum('ぁ'<=c<='ヶ' for c in s); 
        k=sum('一'<=c<='鿿' and c.encode('cp932')[0]<0x98 for c in s)
        bad=sum('｡'<=c<='ﾟ' or (c.encode('cp932')[0]>=0x98 and ord(c)>0x4e00) for c in s)
        if n+k>=2 and n+k>bad*3 and (n+k)*2.5>=len(s) : yield m.start(),s
if __name__=='__main__':
    for r,_,fs in os.walk(sys.argv[1]):
        for f in fs:
            p=os.path.join(r,f)
            if 'VCD' in f or f.endswith('KVB'): continue
            L=list(scan(open(p,'rb').read())); 
            z=[s for o,s in L if len(s)>=4]
            h=[s for s in z if re.search('[ぁ-ん]',s)]
            if h: print(p,len(L),len(z),len(h),sum(map(len,h)),repr(h[len(h)//2][:50]))
