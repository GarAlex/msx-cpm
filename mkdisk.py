#!/usr/bin/env python3
"""Make the free CP/M 2.2 disk, 720 KB or with -1 360 KB (one side): our boot sector, build/CPM.SYS, COPY, NEWDISK and the files in tools/.
usage: M80=/path/to/M80.COM mkdisk.py [-1] OUT.dsk [FILE...]"""
import glob,os,sys
sys.dont_write_bytecode=True
from core import assemble,here
XLT=[0,3,6,1,4,7,2,5,8];BLK=2048;OFF=4;SPT=9
P=lambda f:os.path.join(here,f)
boot=assemble(P('BOOT.MAC'),0x100)[0];copy,new=[assemble(P(n+'.MAC'),0x100)[0] for n in('COPY','NEWDISK')]
one='-1' in sys.argv;sys.argv=[a for a in sys.argv if a!='-1'];SIZE=720 if one else 1440;LAST=170 if one else 350
d=bytearray(b'\xe5'*SIZE*512);s=bytearray(512)
s[0:11]=b'\xeb\xfe\x90CPM 2.2 '
# 0 FATs: macOS would mount the disk as a DOS disk and write over CP/M
s[11:30]=bytes([0,2,2,1,0,0,112,0,SIZE&255,SIZE>>8,0xF8 if one else 0xF9,2 if one else 3,0,9,0,1 if one else 2,0,0,0])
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
    E=256 if one else 128                     # an entry has 16 bytes for block numbers of 1 or 2 bytes
    for x in range(0,max(rec,1),E):
        r=min(E,rec-x);al=b'';last=max(x+r-1,0)//128
        for k in range(0,r,16):
            assert blk<=LAST,'disk full'
            put(blk*BLK,b[(x+k)*128:(x+min(k+16,r))*128].ljust(BLK,b'\x1a'));al+=blk.to_bytes(1 if one else 2,'little');blk+=1
        assert ent<128,'directory full'
        dirb[ent*32:ent*32+32]=(b'\0'+n+bytes([last%32,0,last//32,r-(last-x//128)*128])+al).ljust(32,b'\0');ent+=1
put(0,bytes(dirb));open(sys.argv[1],'wb').write(d)
print(len(files),'files,',blk*2,'KB used')
