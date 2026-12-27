#!/usr/bin/env python3
"""Make a CP/M 2.2 disk from your own copy of the CP/M ROM of a Yamaha YIS-503IIIR.
usage: build.py ROMFILE OUT.dsk [FILE...]
ROMFILE is 503CPM.ROM or any larger file that has this ROM in it. Without FILEs the free programs of tools/ and langs/ go
on the disk. The result contains Yamaha's code: it is for you, do not pass it on."""
import glob,hashlib,os,sys
sys.dont_write_bytecode=True
Y=os.path.dirname(os.path.abspath(__file__));TOP=os.path.dirname(Y);sys.path.insert(0,TOP)
from cpmdisk import disk,entry
SYSTEM='4156018f69b12849c76ce6d5f7f36eb3a9bad015f959534e3d9907a70f2577cd'    # sha256 of 0200h-298Fh: CCP, BDOS, BIOS
def find(data):
    for i in range(0,len(data)-0x3fff,0x2000):
        if hashlib.sha256(data[i+0x200:i+0x2990]).hexdigest()==SYSTEM:return data[i:i+0x4000]
def programs(rom):
    """the programs in the ROM; their list starts at its end and goes down: name, address for page 1, 128 byte records"""
    p=0x4000;r=[]
    while rom[p-1]!=0xff:
        e=rom[p-16:p];a=(e[12]|e[13]<<8)+0x1000;r.append((bytes(e[1:12]),bytes(rom[a:a+e[14]*128])));p-=16
    return r
def main(src,out,*more):
    part=lambda n:open(os.path.join(Y,n),'rb').read()
    rom=find(open(src,'rb').read())
    if not rom:sys.exit(src+': the CP/M of the YIS-503IIIR (V2.2, 1987.10/29) is not in this file, or this is another version')
    s=bytearray(rom[0x200:0x2990]);f=part('RAMFIX.BIN');i=0xE8D2-0xC400
    assert len(f)<=69;s[i:i+69]=f.ljust(69,b'\0')
    files=programs(rom)+[(b'COPY    COM',part('COPY.COM'))]
    have={n for n,_ in files};own=[n[:8].decode().strip() for n,_ in files]
    if not more:more=sorted(glob.glob(TOP+'/tools/*.*'))+sorted(glob.glob(TOP+'/langs/*.*'))
    for n,b in map(entry,more):
        if n in have:continue
        have.add(n);files.append((n,b))
    d,used=disk(part('BOOT.BIN'),bytes(s),files)
    open(out,'wb').write(d);print(out+':',len(files),'files,',used,'KB used. From the ROM:',', '.join(own[:-1]))
if __name__=='__main__':
    if len(sys.argv)<3:sys.exit(__doc__)
    main(*sys.argv[1:])
