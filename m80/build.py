"""Run Microsoft's M80.COM and link its result. From msx-double-computer. M80.COM is not included."""
import glob,os,shutil,subprocess,sys,tempfile
here=os.path.dirname(os.path.abspath(__file__))
def assemble(src,base=0x100):
    """returns the program and the listing; INCLUDE finds files next to the source"""
    m80=os.environ.get('M80') or sys.exit('Set M80=/path/to/M80.COM')
    with tempfile.TemporaryDirectory() as d:
        shutil.copyfile(m80,os.path.join(d,'M80.COM'))
        for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(src)),'*.MAC'))+[src]:
            raw=open(f,'rb').read().rstrip(b'\x1a')
            try:text=raw.decode('utf-8')
            except UnicodeDecodeError:text=raw.decode('koi8-r')
            data=text.replace('\r\n','\n').replace('\n','\r\n').encode('koi8-r')+b'\x1a'
            open(os.path.join(d,os.path.basename(f).upper()),'wb').write(data)
        open(os.path.join(d,'SRC.MAC'),'wb').write(data) # the last one is src
        p=subprocess.run([sys.executable,os.path.join(here,'cpm.py'),d,'M80.COM','SRC,SRC=SRC'],stdin=subprocess.DEVNULL,capture_output=True,text=True)
        if p.returncode or 'No Fatal error' not in p.stdout:sys.exit('M80 failed on '+src+':\n'+p.stdout+p.stderr)
        subprocess.run([sys.executable,os.path.join(here,'rel.py'),os.path.join(d,'SRC.REL'),os.path.join(d,'o'),'%X'%base],check=True)
        return open(os.path.join(d,'o'),'rb').read(),open(os.path.join(d,'SRC.PRN'),encoding='latin1').read()
