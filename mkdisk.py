#!/usr/bin/env python3
"""Make the free CP/M 2.2 disk, 720 KB or with -1 360 KB (one side): our boot sector, build/CPM.SYS, COPY, NEWDISK and the files in tools/.
usage: M80=/path/to/M80.COM mkdisk.py [-1] OUT.dsk [FILE...]"""
import glob,os,sys
sys.dont_write_bytecode=True
from core import assemble,here
from cpmdisk import disk,entry
P=lambda f:os.path.join(here,f)
boot,copy,new=[assemble(P(n+'.MAC'),0x100)[0] for n in('BOOT','COPY','NEWDISK')]
one='-1' in sys.argv;sys.argv=[a for a in sys.argv if a!='-1']
files=[(b'COPY    COM',copy),(b'NEWDISK COM',new)]+[entry(f) for f in sorted(glob.glob(P('tools/*.*')))+sys.argv[2:]]
d,used=disk(boot,open(P('build/CPM.SYS'),'rb').read(),files,one)
open(sys.argv[1],'wb').write(d);print(len(files),'files,',used,'KB used')
