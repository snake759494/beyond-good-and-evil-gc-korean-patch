import struct,os
from PIL import Image,ImageFont,ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# fdkey -> config
FONTS={
 0xd9009ca9:dict(id=1,ttf='NanumSquareNeo-cBd.ttf',cw=20,ch=24,size=19,G=0,W=1024,H=512,ramp=[7,6,5,4,3,2,1,0],dy=0),
 # F2: header widget draws a red/offset shadow pass sampling ~1/256 off -> keep gaps so it never hits neighbours
 0x8f00659e:dict(id=2,ttf='NanumSquareNeo-dEb.ttf',cw=17,ch=19,size=16,G=4,GV=2,ramp=list(range(14,-1,-1)),dy=0),
 # F3: menu widget samples UV shifted by (0,-1/128) and a shadow pass by (-1/128,+~0.5/128) -> narrow tall texture
 0x620022a7:dict(id=3,ttf='NanumSquareNeo-cBd.ttf',cw=11,ch=15,size=11,G=1,GV=4,W=256,H=1024,sh=10,spread=4,blank_space=1,ramp=list(range(15,-1,-1)),dy=0),
 0x8f004b7e:dict(id=4,ttf='tools/fonts/Galmuri11.ttf',cw=14,ch=17,size=12,G=2,ramp=list(range(0,16)),dy=1,pixel=True),
}
VB=bool(os.environ.get('VB'))
if os.environ.get('FONLY'):
    _k=[int(v) for v in os.environ['FONLY'].split(',')]
    FONTS={a:b for a,b in FONTS.items() if b['id'] in _k}
def code_of(g): return ((g//128+1)<<8)|(0x80+g%128)
def bytes_of(g): return bytes([0x80+g//128,0x80+g%128])
def decode_tex(px,W,H):
    im=Image.new('L',(W,H));d=im.load()
    for i,v in enumerate(px[:W*H//2]):
        y,x=divmod(i*2,W); d[x,H-1-y]=v>>4; d[x+1,H-1-y]=v&15
    return im
def encode_tex(im):
    W,H=im.size;d=im.load();out=bytearray(W*H//2)
    for y in range(H):
        sy=H-1-y
        for x in range(0,W,2):
            out[(sy*W+x)//2]=(d[x,y]<<4)|d[x+1,y]
    return bytes(out)
def build(fdkey,texrec,fdrec,chars,cache={}):
    """texrec: texture record payload (header+pixels); fdrec: FONTDESC payload. returns (texrec,fdrec,param,im)
    cfg keys: W,H texture size; cw,ch cell; G/GV horizontal/vertical gap; sh = art shift down (texels) to
    compensate engine UV offset; spread = extra texels inserted between original glyph rows;
    blank_space = point ' ' at an empty cell."""
    cfg=dict(FONTS[fdkey]); ck=(fdkey,len(chars),hash(''.join(chars)))
    if ck in cache: return cache[ck]
    E=lambda k,dflt: type(dflt)(os.environ.get('%s%d'%(k,cfg['id']),cfg.get(k,dflt)))
    h=texrec[:32]; W0,H0=struct.unpack_from('<HH',h,8)
    old=decode_tex(texrec[32:],W0,H0)
    bg=cfg['ramp'][0]
    W=E('W',1024); H=E('H',512); cw,chh=cfg['cw'],cfg['ch']
    G=E('G',0); GV=E('GV',G); SH=E('sh',0); SP=E('spread',0)
    # original glyph entries (top-down image coords)
    n=(len(fdrec)-16)//20; olds=[]
    for i in range(n):
        c,u0,v0,u1,v1=struct.unpack_from('<I4f',fdrec,12+i*20)
        if c==0xff: continue
        olds.append([c,u0*W0,(1-v1)*H0,u1*W0,(1-v0)*H0])
    rows=sorted({round(min(e[2],e[4])) for e in olds if abs(e[4]-e[2])>4})
    def ny(y):
        k=sum(1 for r in rows if r<=round(y)) - 1
        return y+max(k,0)*SP+SH
    oh=H0+len(rows)*SP+SH  # height of reserved original block
    pos=[]
    for y in range(0,H-chh-SH+1,chh+GV):
        for x in range(0,W-cw+1,cw+G):
            if x<W0+2 and y<oh+2: continue
            pos.append((x,y))
    if os.environ.get('TRUNC'): chars=chars[:len(pos)]
    need=len(chars)+(1 if cfg.get('blank_space') else 0)
    assert len(pos)>=need,(hex(fdkey),len(pos),need)
    im=Image.new('L',(W,H),bg)
    if SP:
        for c,x0,y0,x1,y1 in olds:
            ya,yb=min(y0,y1),max(y0,y1); xa,xb=min(x0,x1),max(x0,x1)
            if yb-ya<=4 or xb-xa<1: continue
            box=(int(xa),int(round(ya)),int(round(xb)),int(round(yb)))
            im.paste(old.crop(box),(box[0],int(round(ny(ya)))))
    else:
        im.paste(old,(0,SH))
    font=ImageFont.truetype(os.path.join(ROOT,cfg['ttf']),cfg['size'])
    ramp=cfg['ramp'];L=len(ramp)-1
    d=im.load()
    for g,c in enumerate(chars):
        x0,y0=pos[g]; y0+=SH
        gi=Image.new('L',(cw,chh),0); gd=ImageDraw.Draw(gi)
        if cfg.get('pixel'): gd.fontmode='1'
        bb=gd.textbbox((0,0),c,font=font)
        tx=(cw-(bb[2]-bb[0]))//2-bb[0]
        ty=(chh-(bb[3]-bb[1]))//2-bb[1]+cfg['dy']
        gd.text((tx,ty),c,font=font,fill=255)
        if os.environ.get('DBOX'): gd.rectangle((0,0,cw-1,chh-1),outline=255)
        gp=gi.load()
        for yy in range(chh):
            for xx in range(cw):
                v=gp[xx,yy]
                if v: d[x0+xx,y0+yy]=ramp[min(L,(v*L+127)//255)]
    # FONTDESC (u0,v0=bottom,u1,v1=top)
    ents=[]
    for c,x0,y0,x1,y1 in olds:
        if c==0x20 and cfg.get('blank_space'):
            bx,by=pos[len(chars)]
            ents.append((c,bx/W,1-(by+chh)/H,(bx+(x1-x0))/W,1-by/H)); continue
        if SP: dl=ny(min(y0,y1))-SH-min(y0,y1); y0n,y1n=y0+dl,y1+dl
        else: y0n,y1n=y0,y1
        ents.append((c,x0/W,1-y1n/H,x1/W,1-y0n/H))
    mk=struct.unpack('<f',struct.pack('<I',0x4B4F0000|cfg['id']))[0]
    ents.append((0xff,mk,0,0,0))
    fd=bytearray(fdrec[:12])
    for e in ents: fd+=struct.pack('<I4f',*e)
    fd+=bytes([255,255,255,255])
    nh=bytearray(h); struct.pack_into('<HH',nh,8,W,H)
    nh[4]|=0x10
    tex=bytes(nh)+encode_tex(im)
    param=dict(id=cfg['id'],uv=[(x/W,(x+cw)/W,1-(y+chh)/H,1-y/H) for x,y in pos[:len(chars)]])
    cache[ck]=(tex,bytes(fd),param,im)
    return cache[ck]
