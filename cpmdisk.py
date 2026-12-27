"""The disk format: 80 tracks, 9 sectors, 4 system tracks, 2 KB blocks, 720 KB (or 360 KB, one side)"""
import os
XLT=[0,3,6,1,4,7,2,5,8];BLK=2048;OFF=4;SPT=9
def entry(f):
    """a file of this computer: its CP/M name and its contents"""
    a,_,e=os.path.basename(f).upper().partition('.')
    return a.ljust(8)[:8].encode()+e.ljust(3)[:3].encode(),open(f,'rb').read()
def disk(boot,system,files,one=False):
    """returns the image and the KB in use. system goes to sectors 1-20"""
    SIZE=720 if one else 1440;LAST=170 if one else 350
    d=bytearray(b'\xe5'*SIZE*512);s=bytearray(512)
    s[0:11]=b'\xeb\xfe\x90CPM 2.2 '
    # 0 FATs: macOS would mount the disk as a DOS disk and write over CP/M
    s[11:30]=bytes([0,2,2,1,0,0,112,0,SIZE&255,SIZE>>8,0xF8 if one else 0xF9,2 if one else 3,0,9,0,1 if one else 2,0,0,0])
    assert len(boot)<=512-30;s[30:30+len(boot)]=boot;d[0:512]=s
    assert len(system)<=20*512;d[512:512+len(system)]=system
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
    put(0,bytes(dirb));return bytes(d),blk*2
