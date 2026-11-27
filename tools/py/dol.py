import struct,capstone
class DOL:
    def __init__(s,path):
        s.d=bytearray(open(path,'rb').read()); h=s.d
        s.secs=[]
        for i in range(18):
            off=struct.unpack_from('>I',h,i*4)[0]; ad=struct.unpack_from('>I',h,0x48+i*4)[0]; sz=struct.unpack_from('>I',h,0x90+i*4)[0]
            if sz: s.secs.append((off,ad,sz,i<7))
        s.md=capstone.Cs(capstone.CS_ARCH_PPC,capstone.CS_MODE_32|capstone.CS_MODE_BIG_ENDIAN)
    def o2a(s,o):
        for off,ad,sz,t in s.secs:
            if off<=o<off+sz: return ad+o-off
    def a2o(s,a):
        for off,ad,sz,t in s.secs:
            if ad<=a<ad+sz: return off+a-ad
    def u32(s,a): return struct.unpack_from('>I',s.d,s.a2o(a))[0]
    def dis(s,a,n):
        o=s.a2o(a)
        for k in range(n):
            b=bytes(s.d[o+k*4:o+k*4+4]); l=list(s.md.disasm(b,a+k*4))
            print('%08x: %s'%(a+k*4,(l[0].mnemonic+' '+l[0].op_str) if l else '.word 0x'+b.hex()))
    def text(s):
        for off,ad,sz,t in s.secs:
            if t: yield off,ad,sz
def xrefs(d,target):
    res=[]
    for off,ad,sz in d.text():
        hi={}
        for k in range(0,sz,4):
            w=struct.unpack_from('>I',d.d,off+k)[0]; op=w>>26
            rd=(w>>21)&31; ra=(w>>16)&31; imm=w&0xffff; simm=imm-0x10000 if imm&0x8000 else imm
            if op==15 and ra==0: hi[rd]=(imm<<16,ad+k)
            elif op in (14,24,32,34,36,38,40,44,48,50,52,54) and ra in hi:
                base=hi[ra][0]
                v=(base+(simm if op!=24 else imm))&0xffffffff
                if v==target: res.append(ad+k)
    return res
def callers(d,target):
    r=[]
    for off,ad,sz in d.text():
        W=struct.unpack_from('>%dI'%(sz//4),d.d,off)
        for k,w in enumerate(W):
            if w>>26==18 and w&3==1:
                li=w&0x3fffffc
                if li&0x2000000: li-=0x4000000
                if ad+k*4+li==target: r.append(ad+k*4)
    return r
