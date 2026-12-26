#!/usr/bin/env python3
"""Build Digital Research's CCP and BDOS (dri/*.asm) with M80. The sources stay as they are; this
script rewrites the few things that M80 writes differently."""
import re,os,sys,tempfile
here=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(here,'m80'))
sys.dont_write_bytecode=True
from build import assemble
WORDS={'type':'typex','byte':'bytex','word':'wordx','test':'testx','high':'highx','low':'lowx','user':'userx'}
def convert(text,bios=None):
    out=['\t.8080']
    for l in text.splitlines():
        parts=re.split(r'("[^"]*"|\'[^\']*\')',l);r='';done=False
        for i,x in enumerate(parts):
            if done:break
            if i%2:r+="'"+x[1:-1]+"'";continue
            if ';' in x:x=x[:x.index(';')];done=True
            x=x.replace('_','?').replace('~',' not ').replace('&',' and ')
            x=re.sub(r'\b[a-z]+\b',lambda m:WORDS.get(m[0],m[0]),x);r+=x
        r=r.rstrip()
        if re.match(r'\s*(\.cpu|title)\b',r):continue
        if bios is not None and re.match(r'bios\s+equ',r):r='bios\tequ\t%05Xh'%bios
        if r:out.append(r)
    return '\n'.join(out)+'\n'
def core(base):
    """CCP and BDOS for the address base, 1600h bytes; the BIOS follows"""
    r=b''
    for n,a,size in(('ccp',base,0x800),('bdos',base+0x800,0xE00)):
        t=open(os.path.join(here,'dri',n+'.asm'),encoding='latin1').read()
        i=t.index('\tifdef\torigin')      # the address is given here
        if n=='ccp':t=t[:i]+'bdosl\tequ\t%05Xh\n'%(base+0x800)+t[t.index('tran\tequ'):]
        else:t=t[:i]+t[t.index('ssize\tequ'):]
        with tempfile.TemporaryDirectory() as d:
            f=os.path.join(d,n.upper()+'.MAC');open(f,'w').write(convert(t,base+0x1600))
            b,_=assemble(f,a)
        assert len(b)<=size,(n,len(b));r+=b.ljust(size,b'\0')
    return r
if __name__=='__main__':
    b=core(int(sys.argv[1],16));open(sys.argv[2],'wb').write(b);print(len(b),'bytes')
