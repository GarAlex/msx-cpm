#!/usr/bin/env python3
"""Only after a change of our sources: assemble the ready parts in this folder again. usage: M80=/path/to/M80.COM parts.py"""
import os,sys
sys.dont_write_bytecode=True
Y=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.dirname(Y))
from core import assemble
for src,out,org in(('../BOOT.MAC','BOOT.BIN',0x100),('../COPY.MAC','COPY.COM',0x100),('RAMFIX.MAC','RAMFIX.BIN',0xE8D2),('ROMS503.MAC','ROMS503.COM',0x100)):
    b=assemble(os.path.join(Y,src),org)[0];f=os.path.join(Y,out)
    same=os.path.exists(f) and open(f,'rb').read()==b
    open(f,'wb').write(b);print(out,len(b),'bytes','(as before)' if same else '(NEW)')
