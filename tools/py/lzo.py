def decompress(src, outlen=None):
    ip=0; out=bytearray(); n=len(src)
    def lenext(t,base):
        nonlocal ip
        if t==0:
            t=base
            while src[ip]==0: t+=255; ip+=1
            t+=src[ip]; ip+=1
        return t
    state=0
    t=src[ip]
    if t>17:
        ip+=1; t-=17
        out+=src[ip:ip+t]; ip+=t; state=4 if t>=4 else t
    while True:
        t=src[ip]; ip+=1
        if t>=16 or state==0 and False: pass
        if t<16:
            if state==0:
                t=lenext(t,15)+3
                out+=src[ip:ip+t]; ip+=t; state=4; continue
            elif state<4:
                d=1+(t>>2)+(src[ip]<<2); ip+=1; L=2
            else:
                d=2049+(t>>2)+(src[ip]<<2); ip+=1; L=3
        elif t>=64:
            L=(t>>5)+1; d=1+((t>>2)&7)+(src[ip]<<3); ip+=1
        elif t>=32:
            L=lenext(t&31,31)+2
            v=src[ip]|(src[ip+1]<<8); ip+=2; d=1+(v>>2); t=v
        else:
            L=lenext(t&7,7)+2
            v=src[ip]|(src[ip+1]<<8); ip+=2
            d=((t&8)<<11)+(v>>2)
            if d==0: break
            d+=16384; t=v
        s=len(out)-d
        for k in range(L): out.append(out[s+k])
        st=t&3
        if st: out+=src[ip:ip+st]; ip+=st
        state=st if st else 0
        if L and st==0: state=0
    return bytes(out)

def compress_literal(data):
    # valid LZO1X stream with literals only
    out=bytearray(); n=len(data)
    if n==0: return bytes([17,0,0])
    if n<=238: out.append(17+n)
    else:
        out.append(0); r=n-18
        while r>255: out.append(0); r-=255
        out.append(r)
        if n-3-15<0: pass
    out+=data
    out+=bytes([17,0,0])
    return bytes(out)
