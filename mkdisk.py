#!/usr/bin/env python3
"""Make the free CP/M 2.2 disk: our boot sector, build/CPM.SYS, COPY, NEWDISK and the files in tools/.
usage: M80=/path/to/M80.COM mkdisk.py OUT.dsk [FILE...]"""
import glob,os,sys
sys.dont_write_bytecode=True
from core import assemble,here
XLT=[0,3,6,1,4,7,2,5,8];BLK=2048;OFF=4;SPT=9
P=lambda f:os.path.join(here,f)
boot=assemble(P('BOOT.MAC'),0x100)[0];copy,new=[assemble(P(n+'.MAC'),0x100)[0] for n in('COPY','NEWDISK')]
d=bytearray(b'\xe5'*737280);s=bytearray(512)
s[0:11]=b'\xeb\xfe\x90CPM 2.2 '
# 0 FATs: macOS would mount the disk as a DOS disk and write over CP/M
s[11:30]=bytes([0,2,2,1,0,0,112,0,0xA0,5,0xF9,3,0,9,0,2,0,0,0])
assert len(boot)<=512-30;s[30:30+len(boot)]=boot;d[0:512]=s
b=open(P('build/CPM.SYS'),'rb').read();assert len(b)<=20*512;d[512:512+len(b)]=b
files=[(b'COPY    COM',copy),(b'NEWDISK COM',new)]
for f in sorted(glob.glob(P('tools/*.*')))+sys.argv[2:]:
    a,_,e=os.path.basename(f).upper().partition('.')
    files.append((a.ljust(8)[:8].encode()+e.ljust(3)[:3].encode(),open(f,'rb').read()))
def put(off,data):
    for i in range(0,len(data),512):
        t,r=divmod((off+i)//512,SPT);o=((t+OFF)*SPT+XLT[r])*512;d[o:o+512]=data[i:i+512].ljust(512,b'\x1a')
blk=2;ent=0;dirb=bytearray(b'\xe5'*4096)      # blocks 0 and 1 hold the directory
for n,b in files:
    b+=b'\x1a'*(-len(b)%128);rec=len(b)//128
    for x in range(0,max(rec,1),128):         # an entry is 16 KB: 8 blocks of 2 KB
        r=min(128,rec-x);al=b''
        for k in range(0,r,16):
            assert blk<=350,'disk full'
            put(blk*BLK,b[(x+k)*128:(x+min(k+16,r))*128].ljust(BLK,b'\x1a'));al+=blk.to_bytes(2,'little');blk+=1
        assert ent<128,'directory full'
        dirb[ent*32:ent*32+32]=(b'\0'+n+bytes([x//128%32,0,x//4096,r])+al).ljust(32,b'\0');ent+=1
put(0,bytes(dirb));open(sys.argv[1],'wb').write(d)
print(len(files),'files,',blk*2,'KB used')
