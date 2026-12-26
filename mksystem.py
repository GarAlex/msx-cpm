#!/usr/bin/env python3
"""Build build/CPM.SYS: CCP, BDOS and BIOS, as they are on sectors 1-20 of the disk. M80=/path/to/M80.COM"""
import os,re,sys
sys.dont_write_bytecode=True
from core import core,assemble,here
BASE=0xC400;BIOS=BASE+0x1600;LIMIT=0xEB90
c=os.path.join(here,'build/CORE.BIN')
if not os.path.exists(c):os.makedirs(os.path.dirname(c),exist_ok=True);open(c,'wb').write(core(BASE))
b,prn=assemble(os.path.join(here,'BIOS.MAC'),BIOS)
open(os.path.join(here,'build/BIOS.PRN'),'w').write(prn)
if BIOS+len(b)>LIMIT:sys.exit('BIOS ends at %04X, too long'%(BIOS+len(b)))
k=open(c,'rb').read();d=int(re.search(r'DIRCNT\s+EQU\s+(\w+)h',open(os.path.join(here,'BIOS.MAC')).read())[1],16)-BASE
if k[d-1:d+2]!=b'\xe6\x03\xf5':sys.exit('DIRCNT in BIOS.MAC is wrong')
s=(k+b).ljust(LIMIT-BASE,b'\0')
open(os.path.join(here,'build/CPM.SYS'),'wb').write(s);print('BIOS',len(b),'bytes, end %04X'%(BIOS+len(b)),'of %04X'%LIMIT)
