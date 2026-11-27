"""Jade ff8 texture streams: palette lookup + pixel replacement.
Stream = [u32 size][payload]...; pair descriptors (fmt 0700, keys tex,pal at +32), raw headers (0650 4bpp / 0640 8bpp, 32 B),
palette section (in order of first appearance of pal key in pairs), pixel section (same order as raw headers).
Pixels are linear rows stored bottom-up; 4bpp high nibble first. Palettes: 48/768 = RGB, 64/1024 = RGBA."""
import sys,os,struct,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
FF=b'\xff'*4
def records(s):
    k=0;L=[]
    while k+4<=len(s):
        n=struct.unpack_from('<I',s,k)[0];L.append((k+4,s[k+4:k+4+n]));k+=4+n
    return L
def parse(s):
    L=records(s)
    isr=lambda q:q[:4]==FF and q[6:8] in (b'\x06\x50',b'\x06\x40')
    hdr=[j for j,(o,q) in enumerate(L) if isr(q) and len(q)==32]
    if not hdr: return None
    pairs=[struct.unpack_from('<II',q,32) for o,q in L if q[:4]==FF and q[6:8]==b'\x07\x00']
    last=hdr[-1]
    first=[j for j in range(last+1,len(L)) if L[j][1][:4]==FF and L[j][1][6:8] in (b'\x01\x10',b'\x06\x50',b'\x06\x40') and len(L[j][1])>32][0]
    pals=[L[j][1] for j in range(last+1,first)]
    pix=[j for j in range(first,len(L)) if isr(L[j][1]) and len(L[j][1])>32]
    fa=lambda xs:list(dict.fromkeys(xs))
    tk=fa(a for a,c in pairs);pk=fa(c for a,c in pairs)
    pald=dict(zip(pk,pals));tex2pal={}
    for a,c in pairs: tex2pal.setdefault(a,[]).append(pald.get(c))
    out=[]
    for i,j in enumerate(pix):
        o,q=L[j]; out.append(dict(off=o,data=q,pals=tex2pal.get(tk[i],[]) if i<len(tk) else []))
    return out
def palette(p):
    if len(p) in (48,768): return [tuple(p[i:i+3])+(255,) for i in range(0,len(p),3)]
    return [tuple(p[i:i+4]) for i in range(0,len(p),4)]
def indices(q):
    W,H=struct.unpack_from('<HH',q,8);px=q[32:]
    if q[6:8]==b'\x06\x50': idx=[v for x in px[:W*H//2] for v in (x>>4,x&15)]
    else: idx=list(px[:W*H])
    rows=[idx[y*W:(y+1)*W] for y in range(H)][::-1]
    return W,H,rows
def pack(q,rows):
    W,H=struct.unpack_from('<HH',q,8);flat=[v for r in rows[::-1] for v in r]
    if q[6:8]==b'\x06\x50': px=bytes((flat[i]<<4)|flat[i+1] for i in range(0,len(flat),2))
    else: px=bytes(flat)
    return q[:32]+px+q[32+len(px):]
def render(q,pal):
    W,H,rows=indices(q);P=palette(pal);im=Image.new('RGBA',(W,H));d=im.load()
    for y in range(H):
        for x in range(W): d[x,y]=P[rows[y][x]]
    return im
