"""dump every pixel texture (4bpp 0650 / 8bpp 0640 / 32bpp 0110) of all ff8 streams as grey PNG (dedup)."""
import sys,os,struct,collections,hashlib,pickle
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bf import BF
import txt
from PIL import Image
OUT='work/texdump';os.makedirs(OUT,exist_ok=True)
b=BF('work/ext/files/sally.bf')
recs={};c=collections.Counter()
for i,p in enumerate(b.paths):
    nm=p.split('/')[-1]
    if not(nm.startswith('ff8') and nm.endswith('.bin')): continue
    s=b''.join(txt.chunks(b.read(i)));k=0
    while k+4<=len(s):
        n=struct.unpack_from('<I',s,k)[0];q=s[k+4:k+4+n]
        if q[:4]==b'\xff'*4 and n>32:
            f=q[6:8].hex();W,H=struct.unpack_from('<HH',q,8);px=q[32:]
            bpp={'0650':4,'0640':8,'0110':32}.get(f)
            if bpp and W and H and len(px)>=W*H*bpp//8:
                hs=hashlib.md5(q).hexdigest()[:10]
                recs.setdefault(hs,[]).append((i,k,W,H,f));c[f]+=1
                if len(recs[hs])==1:
                    if bpp==4: im=Image.frombytes('L',(W,H),bytes(v for x in px[:W*H//2] for v in ((x>>4)*17,(x&15)*17)))
                    elif bpp==8: im=Image.frombytes('L',(W,H),px[:W*H])
                    else: im=Image.frombytes('RGBA',(W,H),px[:W*H*4])
                    im.transpose(Image.FLIP_TOP_BOTTOM).save('%s/%s_%dx%d_%s.png'%(OUT,hs,W,H,f))
        k+=4+n
print(c,len(recs))
pickle.dump(recs,open('work/texrecs.pkl','wb'))
