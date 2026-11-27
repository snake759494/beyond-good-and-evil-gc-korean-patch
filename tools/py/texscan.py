import sys,os,struct,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bf import BF
import txt
b=BF('work/ext/files/sally.bf')
cnt=collections.Counter(); ex={}
for i,p in enumerate(b.paths):
    nm=p.split('/')[-1]
    if not(nm.startswith('ff8') and nm.endswith('.bin')): continue
    s=b''.join(txt.chunks(b.read(i)))
    k=0
    while True:
        k=s.find(b'\xff\xff\xff\xff',k)
        if k<4: 
            if k<0: break
            k+=4; continue
        n=struct.unpack_from('<I',s,k-4)[0]
        if 32<=n<=8<<20 and k-4+4+n<=len(s):
            h=s[k:k+32]
            W,H=struct.unpack_from('<HH',h,8)
            if W in (8,16,32,64,128,256,512,1024) and H in (8,16,32,64,128,256,512,1024):
                key=(h[4:8].hex(),h[12:16].hex(),n-32==0, (n-32)*8//(W*H) if n>32 else 0)
                cnt[key]+=1; ex.setdefault(key,(nm,k,W,H,h.hex()))
                k+=n; continue
        k+=4
for k,v in cnt.most_common(40): print(v,k,ex[k])
