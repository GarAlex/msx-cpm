"""Link several M80 modules (.REL) at given addresses. Used for BBC BASIC."""
class Rel:
    def __init__(s,b):s.b=b;s.p=0
    def g(s,n):
        v=0
        for _ in range(n):v=v<<1|(s.b[s.p>>3]>>(7-s.p%8)&1);s.p+=1
        return v
    def w(s):
        l=s.g(8);return l|s.g(8)<<8
def link(mods):
    """mods: list of (name, REL bytes, address or None for 'behind the one before').
    returns the memory from the first address to the last loaded byte, and the public symbols"""
    M=bytearray(65536);pub={};todo=[];hi=0;nxt=0;first=mods[0][2]
    for name,data,base in mods:
        if base is None:base=nxt
        r=Rel(data);pc=base;top=base;ext=[]
        while 1:
            if not r.g(1):M[pc]=r.g(8);pc+=1;hi=max(hi,pc);top=max(top,pc);continue
            t=r.g(2)
            if t==3:raise SystemExit(name+': COMMON is not supported')
            if t:
                v=(r.w()+base)&0xffff if t==1 else None
                if t==2:raise SystemExit(name+': DSEG is not supported')
                M[pc]=v&255;M[pc+1]=v>>8;pc+=2;hi=max(hi,pc);top=max(top,pc);continue
            c=r.g(4)
            if c==15:break
            if 5<=c<=14:
                k=r.g(2);a=r.w()
                if k==1:a=(a+base)&0xffff
            if c<=7:n=''.join(chr(r.g(8)) for _ in range(r.g(3)))
            if c==6:todo.append((name,n,a))
            elif c==7:
                if n in pub:raise SystemExit(name+': defined twice: '+n)
                pub[n]=a
            elif c in(8,9):todo.append((name,None,(pc,a)))
            elif c==11:pc=a;top=max(top,pc)
            elif c==13:top=max(top,a if a>=base else base+a)
            elif c==14:break
        nxt=top
        for q in pub:pass
    fix=[(a[0],a[1]) for m,n,a in todo if n is None]
    for m,n,a in todo:
        if n is None:continue
        if n not in pub:raise SystemExit(m+': undefined '+n)
        while a:
            x=M[a]|M[a+1]<<8;M[a]=pub[n]&255;M[a+1]=pub[n]>>8;a=x
    for a,o in fix:
        v=(M[a]|M[a+1]<<8)+o;M[a]=v&255;M[a+1]=v>>8&255
    return bytes(M[first:hi]),pub
