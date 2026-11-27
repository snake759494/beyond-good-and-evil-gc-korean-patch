import sys,os,struct,json,glob,shutil,re,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bf import BF
import lzo,txt,fontgen,patch_dol
import lzallright
LZ=lzallright.LZOCompressor()
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W=os.path.join(ROOT,'work'); EXT=os.path.join(W,'ext')
CH=256000
FF4=bytes([255,255,255,255])
def compress_stream(s):
    out=bytearray()
    for i in range(0,len(s),CH):
        part=s[i:i+CH]; c=LZ.compress(part)
        out+=struct.pack('<II',len(part),len(c))+c
    out+=bytes(8)
    while (len(out)+4)%2048: out.append(0)
    return bytes(out)
def load_tr():
    en=json.load(open(os.path.join(W,'en_unique.json'),encoding='utf-8'))
    ko={}
    for f in glob.glob(os.path.join(W,'tr','ko_?.json'))+glob.glob(os.path.join(W,'tr','ko_test.json')):
        ko.update(json.load(open(f,encoding='utf-8')))
    m={}
    for i,e in enumerate(en):
        k=ko.get(str(i))
        if k is not None: m[e.encode('latin1')]=k
    return m
def charset(m):
    cs=set()
    for v in m.values():
        for c in v:
            if 0xac00<=ord(c)<=0xd7a3: cs.add(c)
    return sorted(cs)
def enc(s,gi):
    out=bytearray()
    for c in s:
        o=ord(c)
        if o<0x80: out.append(o)
        elif c in gi: out+=fontgen.bytes_of(gi[c])
        else: raise ValueError('bad char %r in %r'%(c,s))
    return bytes(out)
def rebuild_text(x,blocks,m,gi):
    out=bytearray();p=0
    for o,l,strs in blocks:
        out+=x[p:o]
        new=[enc(m[s],gi) if s in m else s for s in strs]
        offs=[];S=bytearray()
        for t in new: offs.append(len(S)); S+=t+bytes(1)
        out+=struct.pack('<I',4*len(offs))+struct.pack('<%dI'%len(offs),*offs)+struct.pack('<I',len(S))+S
        p=o+l
    out+=x[p:]
    return bytes(out)
def rebuild_tex(s,chars):
    params={};out=bytearray();p=0;changed=False;hdrs=[]
    k=s.find(b'FONTDESC')
    sizes=sorted(set(32+w*h*bp//8 for w in (16,32,64,128,256,512,1024) for h in (16,32,64,128,256,512,1024) for bp in (4,8)))
    while k>=0:
        fdn=struct.unpack_from('<I',s,k-4)[0]; fd=s[k:k+fdn]
        hit=None
        for n in sizes:
            q=k-4-n-4
            if q>=0 and struct.unpack_from('<I',s,q)[0]==n and s[q+4:q+8]==FF4:
                hit=(q,n);break
        if hit:
            q,n=hit; r=s[q+4:q+4+n]; key=struct.unpack_from('<I',r,16)[0]
            if key in fontgen.FONTS and q>=p:
                tex,nfd,param,im=fontgen.build(key,r,fd,chars)
                out+=s[p:q]+struct.pack('<I',len(tex))+tex+struct.pack('<I',len(nfd))+nfd
                hdrs.append((struct.pack('<I',32)+r[:32],struct.pack('<I',32)+tex[:32]))
                p=k+fdn;params[param['id']]=param;changed=True
        k=s.find(b'FONTDESC',k+8)
    out+=s[p:]
    out=bytes(out)
    for a,b2 in hdrs:
        assert a in out
        out=out.replace(a,b2)
    return (out if changed else None),params
def build_iso(files,dolpath,out):
    sysd=os.path.join(EXT,'sys')
    boot=bytearray(open(os.path.join(sysd,'boot.bin'),'rb').read())
    bi2=open(os.path.join(sysd,'bi2.bin'),'rb').read()
    app=open(os.path.join(sysd,'apploader.img'),'rb').read()
    dol=open(dolpath,'rb').read()
    fst=bytearray(open(os.path.join(sysd,'fst.bin'),'rb').read())
    n=struct.unpack_from('>I',fst,8)[0]; strt=n*12
    def name(i):
        o=struct.unpack_from('>I',fst,i*12)[0]&0xffffff; e=fst.index(b'\0',strt+o); return fst[strt+o:e].decode('latin1')
    # path resolution
    paths={};stack=[(0,n,'')]
    i=1;dirs=[(n,'')]
    def walk(i,end,pre):
        while i<end:
            fl=fst[i*12]
            if fl==1:
                nxt=struct.unpack_from('>I',fst,i*12+8)[0]; walk(i+1,nxt,pre+name(i)+'/'); i=nxt
            else: paths[i]=pre+name(i); i+=1
    walk(1,n,'')
    pos=0x2440+len(app); pos=(pos+31)&~31
    dolo=pos; pos+=len(dol); pos=(pos+31)&~31
    fsto=pos; pos+=len(fst); pos=(pos+0x7fff)&~0x7fff
    struct.pack_into('>III',boot,0x420,dolo,fsto,len(fst)); struct.pack_into('>I',boot,0x42c,len(fst))
    order=sorted(paths,key=lambda i:(paths[i]=='sally.bf',i))
    plan=[]
    for i in order:
        src=files.get(paths[i],os.path.join(EXT,'files',paths[i])); sz=os.path.getsize(src)
        struct.pack_into('>II',fst,i*12+4,pos,sz); plan.append((pos,src,sz)); pos+=sz; pos=(pos+0x7fff)&~0x7fff
    assert pos<=1459978240,('too big',pos)
    with open(out,'wb') as f:
        f.write(boot);f.seek(0x440);f.write(bi2);f.seek(0x2440);f.write(app)
        f.seek(dolo);f.write(dol);f.seek(fsto);f.write(fst)
        for p,src,sz in plan:
            f.seek(p)
            with open(src,'rb') as g: shutil.copyfileobj(g,f,16<<20)
        f.truncate(1459978240)
    print('iso',out,hex(pos))
def main(out_iso):
    t=time.time()
    m=load_tr(); chars=charset(m); gi={c:i for i,c in enumerate(chars)}
    print('translations',len(m),'glyphs',len(chars)); assert len(chars)<=1920
    b=BF(os.path.join(EXT,'files','sally.bf'))
    new={};params={}
    IMG={}
    TPD=os.path.join(W,'texpatch');TGD=os.path.join(W,'tgt')
    for f in glob.glob(os.path.join(TPD,'*.bin')):
        IMG[open(os.path.join(TGD,os.path.basename(f)),'rb').read()]=open(f,'rb').read()
    def imgpatch(s):
        c=0
        for a,b2 in IMG.items():
            if a in s: s=s.replace(a,b2);c+=1
        return s,c
    for i,p in enumerate(b.paths):
        nm=p.split('/')[-1]
        if nm.startswith('fd2') and nm.endswith('.bin'):
            x=b''.join(txt.chunks(b.read(i))); bl=txt.find_blocks(x)
            new[i]=compress_stream(rebuild_text(x,bl,m,gi))
        elif nm.startswith('ff8') and nm.endswith('.bin'):
            s=b''.join(txt.chunks(b.read(i)))
            s,ic=imgpatch(s)
            ns,pp=(rebuild_tex(s,chars) if b'FONTDESC' in s else (None,{})); params.update(pp)
            if ns: new[i]=compress_stream(ns)
            elif ic: new[i]=compress_stream(s)
    print('changed files',len(new),'fonts',sorted(params),time.time()-t)
    nbf=os.path.join(W,'sally_new.bf')
    src=open(os.path.join(EXT,'files','sally.bf'),'rb')
    order=sorted(range(b.nfiles),key=lambda i:b.ent[i][0])
    first=b.ent[order[0]][0]
    src.seek(0); head=bytearray(src.read(first))
    with open(nbf,'wb') as f:
        f.write(head); pos=first
        for i in order:
            if i in new: data=struct.pack('<I',len(new[i]))+new[i]; sz=len(new[i])
            else:
                src.seek(b.ent[i][0]); sz=struct.unpack('<I',src.read(4))[0]; data=struct.pack('<I',sz)+src.read(sz)
            f.seek(pos); f.write(data)
            struct.pack_into('<I',head,0x44+i*8,pos); struct.pack_into('<I',head,b.fi_off+i*84,sz)
            pos+=len(data); pos=(pos+0x7ff)&~0x7ff
        f.seek(pos-1); f.write(bytes(1))
        f.seek(0); f.write(head)
    print('bf size',hex(pos))
    pl=[params[k] for k in sorted(params)]
    json.dump(pl,open(os.path.join(W,'params.json'),'w'))
    dolp=os.path.join(W,'main_new.dol')
    patch_dol.build(os.path.join(EXT,'sys','main.dol'),dolp,pl)
    build_iso({'sally.bf':nbf},dolp,out_iso)
    os.remove(nbf)
    print('done',time.time()-t)
if __name__=='__main__': main(sys.argv[1])
