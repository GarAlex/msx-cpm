#!/usr/bin/env python3
"""Build BBCBASIC.COM from R. T. Russell's sources (src/) and MSXTERM.MAC.
usage: M80=/path/to/M80.COM bbcbasic/build.py [OUT.COM]"""
import hashlib,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode=True
here=os.path.dirname(os.path.abspath(__file__));m=os.path.join(here,'../m80');sys.path.insert(0,m)
from link import link
# names that mean something else to M80; only the places that use them as labels are changed
WORDS='TYPE OUT RES SET LOW HIGH NOT AND OR XOR MOD SHL SHR EQ NE LT LE GT GE PAGE IF END'.split()
def convert(t):
    out=['\t.Z80']
    for l in t.replace('\r','').replace('\x1a','').split('\n'):
        c=l.split(';')[0] if "'" not in l else l
        c=re.sub(r'\b0x([0-9A-Fa-f]+)',r'0\1H',c);c=re.sub(r'^\.1\b','XDOT1:',c);c=re.sub(r', \.1\b',', XDOT1',c)
        for w in WORDS:
            n='X'+w
            c=re.sub(r'^%s\b'%w,n,c)
            c=re.sub(r'^((?:\w+:)?\s+(?:CALL|JP|JR|DJNZ|DEFW|EXTRN|GLOBAL)\s+(?:(?:NZ|Z|NC|C|P|M|PE|PO)\s*,\s*)?)%s\b'%w,r'\g<1>'+n,c)
            c=re.sub(r'^((?:\w+:)?\s+LD\s+[^;\']*?[,(])%s\b'%w,r'\g<1>'+n,c)
        out.append(c)
    return '\r\n'.join(out)+'\r\n\x1a'
def assemble(name,text):
    m80=os.environ.get('M80') or sys.exit('Set M80=/path/to/M80.COM')
    text=text.encode('latin1');cache=os.path.join(here,'../build/bbc',name+hashlib.sha1(text).hexdigest()[:12])
    if os.path.exists(cache+'.rel'):return open(cache+'.rel','rb').read(),open(cache+'.prn',encoding='latin1').read()
    with tempfile.TemporaryDirectory() as d:
        shutil.copyfile(m80,os.path.join(d,'M80.COM'));open(os.path.join(d,'SRC.MAC'),'wb').write(text)
        p=subprocess.run([sys.executable,os.path.join(m,'cpm.py'),d,'M80.COM','SRC,SRC=SRC'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
        prn=open(os.path.join(d,'SRC.PRN'),encoding='latin1').read() if os.path.exists(os.path.join(d,'SRC.PRN')) else ''
        if p.returncode or 'No Fatal error' not in p.stdout:
            return None,(name+':\n'+p.stdout[-600:]+p.stderr[-600:]+'\n'.join([l for l in prn.split('\n') if re.match(r'^[A-Z] ',l)][:25]))
        rel=open(os.path.join(d,'SRC.REL'),'rb').read();os.makedirs(os.path.dirname(cache),exist_ok=True)
        open(cache+'.prn','w',encoding='latin1').write(prn);open(cache+'.rel','wb').write(rel);return rel,prn
def build():
    names=['main','exec','eval','fpp','sorry','cmos','ram']
    own=[open(os.path.join(here,n+'.MAC')).read().replace('\n','\r\n')+'\x1a' for n in('MSXTERM','MSXCAPS')]
    src=own[:1]+[convert(open(os.path.join(here,'src',n+'.z80'),encoding='latin1').read()) for n in names]+own[1:]
    with ThreadPoolExecutor(4) as e:res=list(e.map(assemble,['MSXTERM']+names+['MSXCAPS'],src))
    if any(r is None for r,_ in res):sys.exit('\n'.join(p for r,p in res if r is None))
    rel=[r for r,_ in res]
    code=[('MSXTERM',rel[0],0x100)]+[(n,r,0x200 if n=='main' else None) for n,r in zip(names[:-1],rel[1:])]+[('MSXCAPS',rel[-1],None)]
    b,pub=link(code+[('ram',rel[-2],0x3B00)])
    if len(b)+0x100>0x3B00:sys.exit('the program is too long: %04X'%(len(b)+0x100))
    if pub['EDTAB']!=0x1F4:sys.exit('MSXTERM.MAC is not 256 bytes long: %04X'%pub['EDTAB'])
    return b,pub
if __name__=='__main__':
    b,pub=build();o=sys.argv[1] if len(sys.argv)>1 else os.path.join(here,'../langs/BBCBASIC.COM')
    open(o,'wb').write(b);print(len(b),'bytes, end %04X'%(len(b)+0x100),'edit table',b[0xF4:0x100].hex())
