"""ELF 문자열 추출: work/elf_src.tsv (파일오프셋, 최대바이트, 원문)"""
import re,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
e=open(R+'/work/org/SLPS_202.28','rb').read()
def strings(lo=0xb0000,hi=0x10f000):
    p=lo
    for m in re.finditer(rb'[^\0]+\0+',e[lo:hi]):
        a=lo+m.start(); b=m.group().rstrip(b'\0')
        try:s=b.decode('cp932')
        except: continue
        if not re.search('[ぁ-んァ-ヶ一-龥Ａ-Ｚａ-ｚ０-９]',s): continue
        if any(ord(c)<32 and c not in '\n\r\t' for c in s) or re.search('[｡-ﾟ-]',s): continue
        yield a,len(m.group())-1,s
if __name__=='__main__':
    n=0
    for a,c,s in strings(): print(f'{a:x}\t{c}\t{s!r}')
