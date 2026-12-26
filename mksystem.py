#!/usr/bin/env python3
"""Build build/CPM.SYS: CCP, BDOS and BIOS, as they are on sectors 1-20 of the disk. M80=/path/to/M80.COM"""
import os,sys
sys.dont_write_bytecode=True
from core import core,assemble,here
BASE=0xC400;BIOS=BASE+0x1600;LIMIT=0xEB90
c=os.path.join(here,'build/CORE.BIN')
if not os.path.exists(c):os.makedirs(os.path.dirname(c),exist_ok=True);open(c,'wb').write(core(BASE))
b,prn=assemble(os.path.join(here,'BIOS.MAC'),BIOS)
open(os.path.join(here,'build/BIOS.PRN'),'w').write(prn)
if BIOS+len(b)>LIMIT:sys.exit('BIOS ends at %04X, too long'%(BIOS+len(b)))
s=(open(c,'rb').read()+b).ljust(LIMIT-BASE,b'\0')
open(os.path.join(here,'build/CPM.SYS'),'wb').write(s);print('BIOS',len(b),'bytes, end %04X'%(BIOS+len(b)),'of %04X'%LIMIT)
