"""Redraw English words in ff8 textures with Korean, fitted to the measured original word boxes.
python texpatch.py  -> work/texpatch/<hash>.bin (new payload) + previews. Sources: work/tgt/<hash>.bin/.pal (from texdump)."""
import sys,os,struct,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import teximg
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TG=os.path.join(ROOT,'work','tgt');OUT=os.path.join(ROOT,'work','texpatch')
F={'b':'NanumSquareNeo-dEb.ttf','c':'NanumSquareNeo-cBd.ttf','h':'NanumSquareNeo-eHv.ttf'}
S=8
def layer(text,box,st):
    """RGBA layer of box size with text drawn by style st"""
    x0,y0,x1,y1=box;W,H=x1-x0+1,y1-y0+1
    font_h=st['h']  # target glyph height in texels (Hangul ink height)
    fp=os.path.join(ROOT,F[st.get('font','b')])
    sz=font_h*S*1.15
    while True:
        fo=ImageFont.truetype(fp,int(sz))
        bb=fo.getbbox(text);tw=bb[2]-bb[0];th=bb[3]-bb[1]
        pad=(st.get('ow',0)+st.get('hw',0))*S
        if th>font_h*S*1.02: sz*=0.98;continue
        if tw+2*pad+abs(st.get('shear',0))*th>W*S: sz*=0.97;continue
        break
    m=Image.new('L',(W*S,H*S),0);dr=ImageDraw.Draw(m)
    al=st.get('align','l')
    if al=='l': x=pad-bb[0]+st.get('dx',0)*S
    else: x=(W*S-tw)/2-bb[0]+st.get('dx',0)*S
    y=(H*S-th)/2-bb[1]+st.get('dy',0)*S
    dr.text((x,y),text,font=fo,fill=255)
    if st.get('shear'):
        k=st['shear'];m=m.transform(m.size,Image.AFFINE,(1,k,-k*H*S/2,0,1,0),Image.BICUBIC)
    lay=Image.new('RGBA',m.size,(0,0,0,0))
    def dil(img,r):
        r=int(round(r*S))
        return img.filter(ImageFilter.MaxFilter(2*r+1)) if r>0 else img
    if st.get('hw'):
        hm=dil(m,st['ow']+st['hw']).filter(ImageFilter.GaussianBlur(st['hw']*S/2))
        hm=hm.point(lambda v:int(v*st.get('ha',0.6)))
        lay.paste(Image.new('RGBA',m.size,st.get('hc',(0,0,0,255))),(0,0),hm)
    if st.get('ow'):
        om=dil(m,st['ow']);lay.paste(Image.new('RGBA',m.size,st['oc']),(0,0),om)
    ft,fb=st['fill'],st.get('fill2',st['fill'])
    g=Image.new('RGBA',m.size)
    gd=ImageDraw.Draw(g)
    for yy in range(m.size[1]):
        t=min(1,max(0,(yy-(y+bb[1]))/max(1,th)))
        gd.line([(0,yy),(m.size[0],yy)],fill=tuple(int(ft[i]+(fb[i]-ft[i])*t) for i in range(4)))
    lay.paste(g,(0,0),m)
    return lay.resize((W,H),Image.BOX)
def quant(c,P):
    a=c[3]/255
    best=None
    for i,p in enumerate(P):
        b=p[3]/255
        d=sum((c[k]*a-p[k]*b)**2 for k in range(3))+((c[3]-p[3])*1.5)**2
        if best is None or d<best[0]: best=(d,i)
    return best[1]
def apply(h,jobs,clear):
    q=open(os.path.join(TG,h+'.bin'),'rb').read();pal=open(os.path.join(TG,h+'.pal'),'rb').read()
    P=teximg.palette(pal);W,H,rows=teximg.indices(q)
    img=teximg.render(q,pal);orig=img.copy()
    for (x0,y0,x1,y1),col in clear:
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                img.putpixel((x,y),col if col else (0,0,0,0))
    for text,box,st in jobs:
        L=layer(text,box,st);base=img.crop((box[0],box[1],box[2]+1,box[3]+1))
        base.alpha_composite(L) if st.get('over',True) else None
        img.paste(base,(box[0],box[1]))
    cache={}
    for y in range(H):
        for x in range(W):
            c=img.getpixel((x,y))
            if c!=orig.getpixel((x,y)):
                if c not in cache: cache[c]=quant(c,P)
                rows[y][x]=cache[c]
    nq=teximg.pack(q,rows)
    os.makedirs(OUT,exist_ok=True)
    open(os.path.join(OUT,h+'.bin'),'wb').write(nq)
    a=teximg.render(q,pal);b=teximg.render(nq,pal)
    pv=Image.new('RGBA',(W*2+4,H),(255,0,255,255));pv.alpha_composite(a,(0,0));pv.alpha_composite(b,(W+4,0))
    pv.resize((pv.width*4,pv.height*4),Image.NEAREST).save(os.path.join(OUT,h+'_pv.png'))
    return nq
# ---------------- jobs ----------------
CTRL=dict(h=15,font='b',fill=(200,200,200,255),fill2=(96,96,96,255),ow=1,oc=(0,0,0,255),hw=1,ha=0.55)
def ctrl():
    W=[ # (english fill box) -> korean ; boxes from measure (fill x0,x1 ; line y0,y1)
     ('공격',6,42,5,23),('사격',50,97,5,23),('숙이기',133,190,5,23),('조종',198,241,5,23),
     ('가속',34,123,32,49),('점프',137,179,32,49),
     ('사진',3,50,55,73),('모드',59,106,55,73),
     ('구르기',4,62,80,97),('회피',70,123,80,97),
     ('카메라',4,50,104,118),('이동',58,122,104,118),('버튼',198,252,104,118)]
    keep=[(102,3,125,25),(1,30,27,51),(111,53,125,75),(133,53,183,75)]
    clear=[]
    for t,x0,x1,y0,y1 in W:
        for y in range(y0-4,y1+5):
            for x in range(x0-4,x1+5):
                if 0<=x<256 and 0<=y<128 and not any(a<=x<=c and b<=y<=d for a,b,c,d in keep): clear.append(((x,y,x,y),None))
    jobs=[(t,(x0-2,y0-2,x1+2,y1+2),CTRL) for t,x0,x1,y0,y1 in W]
    return apply('f71eaf1183',jobs,clear)
def news():
    st=dict(h=13,font='h',fill=(255,255,255,255),align='c')
    clear=[((0,0,127,31),(0,0,0,255))]
    return apply('8f39c3451b',[('펜 디글러',(2,1,125,15),st),('HTV 뉴스',(2,16,125,30),st)],clear)
def hud():
    st=dict(h=8,font='h',fill=(255,255,255,255),ow=1,oc=(40,40,40,255),hw=0.6,ha=0.4,shear=0.25,dx=1)
    B=[(39,67,59,76),(60,67,83,76),(84,67,104,76),(39,79,60,87)]
    clear=[((x0,y0,x1,y1),None) for x0,y0,x1,y1 in B]
    return apply('39eb33a7b8',[('위',(x0,y0,x1,y1),st) for x0,y0,x1,y1 in B],clear)
def closed():
    q=open(os.path.join(TG,'9fa7601c66.bin'),'rb').read();pal=open(os.path.join(TG,'9fa7601c66.pal'),'rb').read()
    im=teximg.render(q,pal)
    return im
if __name__=='__main__':
    ctrl();news();hud()
    print('ok')
