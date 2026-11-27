import struct,sys,keystone,json
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from dol import DOL
ks=keystone.Ks(keystone.KS_ARCH_PPC,keystone.KS_MODE_PPC32|keystone.KS_MODE_BIG_ENDIAN)
CAVE=0x8042e4c0
def asm(src,addr):
    src='\n'.join(l.split('#')[0] for l in src.splitlines())
    b,_=ks.asm(src,addr); return bytes(b)
def br(frm,to,link=False):
    return struct.pack('>I',(18<<26)|((to-frm)&0x3fffffc)|(1 if link else 0))
# sites: (add_addr, Freg, Oreg, Dreg, clrlwi_addr)
SITES=[(0x801c5d88,5,4,4,0x801c5d54),(0x801dfc00,0,4,0,0x801dfb84),(0x801dfd08,8,15,15,0x801dfcd8),
       (0x801e544c,7,4,4,0x801e5414),(0x801e5538,7,3,3,0x801e5504),(0x801ed2c0,5,4,4,0x801ed258)]
def build(dolin,dolout,params):
    d=DOL(dolin); code=bytearray(); a=CAVE
    def put(b):
        nonlocal a; code.extend(b); a+=len(b)
    labels={}
    ptab=a; put(bytes(12*len(params)+4))
    hdr=bytearray()
    for f in params:
        t=a; put(b''.join(struct.pack('>4f',*e) for e in f['uv']))
        hdr+=struct.pack('>3I',0x4B4F0000|f['id'],len(f['uv']),t)
    hdr+=struct.pack('>I',0)
    code[ptab-CAVE:ptab-CAVE+len(hdr)]=hdr
    while a%32: put(bytes(1))
    # core: r3=F r4=O -> r3
    core=a
    src=f'''
    addi 5,4,-12
    srwi 5,5,4
    cmplwi 5,0xe0
    blt Lnorm
    addi 5,5,0x20
    lwz 6,{0xc+0xdf*16}(3)
    lis 7,{ptab>>16}
    ori 7,7,{ptab&0xffff}
Lloop:
    lwz 8,0(7)
    cmplwi 8,0
    beq Lspace
    cmplw 8,6
    beq Lfound
    addi 7,7,12
    b Lloop
Lspace:
    addi 3,3,12
    blr
Lfound:
    srwi 8,5,8
    addi 8,8,-1
    slwi 8,8,7
    andi. 9,5,0x7f
    add 8,8,9
    lwz 9,4(7)
    cmplw 8,9
    bge Lspace
    lwz 9,8(7)
    slwi 8,8,4
    add 3,9,8
    blr
Lnorm:
    add 3,3,4
    blr
'''
    put(asm(src,a))
    while a%32: put(b'\0')
    patches=[]
    for (ad,F,O,D,clr) in SITES:
        st=a
        s=['stwu 1,-0x60(1)','stw 0,8(1)','mflr 0','stw 0,12(1)','mfcr 0','stw 0,0x58(1)']
        s+=['stw %d,%d(1)'%(r,0x10+(r-3)*4) for r in range(3,13)]
        s+=['lwz 3,8(1)' if F==0 else 'mr 3,%d'%F if F!=3 else 'lwz 3,0x10(1)']
        s+=['lwz 4,8(1)' if O==0 else 'mr 4,%d'%O if O not in(3,4) else 'lwz 4,%d(1)'%(0x10+(O-3)*4)]
        s1='\n'.join(s); b1=asm(s1,a); put(b1)
        put(br(a,core,True))
        s=['stw 3,0x5c(1)','lwz 0,0x58(1)','mtcrf 0xff,0','lwz 0,12(1)','mtlr 0']
        s+=['lwz %d,%d(1)'%(r,0x10+(r-3)*4) for r in range(3,13)]
        s+=['lwz 0,8(1)','lwz %d,0x5c(1)'%D,'addi 1,1,0x60']
        put(asm('\n'.join(s),a)); put(br(a,ad+4))
        patches.append((ad,br(ad,st)))
        # clrlwi rX,rY,24 -> 20
        w=struct.unpack_from('>I',d.d,d.a2o(clr))[0]
        assert (w>>26)==21 and ((w>>6)&31)==24, hex(clr)
        w=(w&~(31<<6))|(20<<6); patches.append((clr,struct.pack('>I',w)))
    while a%32: put(b'\0')
    # parser stub at 0x801e4208
    ps=a
    src=f'''
    lbz 0,0(28)
    cmplwi 0,0x80
    blt Ls
    cmplwi 0,0x8e
    bgt Ls
    lbz 3,1(28)
    cmplwi 3,0x80
    blt Ls
    slwi 0,0,8
    add 3,0,3
    addi 0,3,-0x7f00
    addi 28,28,1
    b Ld
Ls:
    lis 3,0x8038
    ori 3,3,0x1620
    slwi 0,0,2
    lwzx 0,3,0
Ld:
'''
    put(asm(src,a)); put(br(a,0x801e421c))
    patches.append((0x801e4208,br(0x801e4208,ps)))
    while a%32: put(b'\0')
    end=a
    # arena lo -> end aligned
    newlo=(end+0x1f)&~0x1f
    patches.append((0x801fb60c,struct.pack('>I',0x60000000)))
    patches.append((0x801fb610,asm('lis 3,%d'%((newlo+0x8000)>>16),0x801fb610)))
    patches.append((0x801fb614,asm('addi 3,3,%d'%((newlo&0xffff)-(0x10000 if newlo&0x8000 else 0)),0x801fb614)))
    sel=os.environ.get('PSEL')
    if sel is not None:
        keep=[int(v,16) for v in sel.split(',') if v]
        patches=[x for x in patches if x[0] in keep]
    patches.append((0x801fb648,asm('lis 3,%d'%((newlo+0x8000)>>16),0x801fb648)))
    patches.append((0x801fb64c,asm('addi 3,3,%d'%((newlo&0xffff)-(0x10000 if newlo&0x8000 else 0)),0x801fb64c)))
    patches.append((0x801c9518,asm('li 5,0x400',0x801c9518)))
    for ad,b in patches:
        o=d.a2o(ad); d.d[o:o+len(b)]=b
    # add text section (slot 3..6)
    h=d.d
    slot=[i for i in range(7) if struct.unpack_from('>I',h,0x90+i*4)[0]==0][0]
    off=len(h); off=(off+31)&~31
    h.extend(bytes(off-len(h))); h.extend(code)
    while len(h)%32: h.append(0)
    struct.pack_into('>I',h,slot*4,off); struct.pack_into('>I',h,0x48+slot*4,CAVE); struct.pack_into('>I',h,0x90+slot*4,len(code))
    open(dolout,'wb').write(h)
    print('cave %x-%x arena %x slot %d'%(CAVE,end,newlo,slot))
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],json.load(open(sys.argv[3])))
