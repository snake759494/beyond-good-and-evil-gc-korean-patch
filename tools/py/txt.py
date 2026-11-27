import struct,sys
import lzo
def chunks(d):
    p=0;out=[]
    while p+8<=len(d):
        u,c=struct.unpack_from('<II',d,p)
        if u==0 and c==0: break
        out.append(lzo.decompress(d[p+8:p+8+c])); p+=8+c
    return out
def find_blocks(x):
    res=[];p=0;n=len(x)
    while p+8<n:
        T=struct.unpack_from('<I',x,p)[0]
        if 4<=T<0x40000 and T%4==0 and p+8+T<=n:
            k=T//4; offs=struct.unpack_from('<%dI'%k,x,p+4)
            S=struct.unpack_from('<I',x,p+4+T)[0]
            if offs[0]==0 and 0<S<0x100000 and p+8+T+S<=n and all(offs[i]<offs[i+1] for i in range(k-1)) and offs[-1]<S:
                st=p+8+T; s=x[st:st+S]
                if s[-1]==0 and all(s[o-1]==0 for o in offs[1:]):
                    strs=[s[offs[i]:(offs[i+1] if i+1<k else S)] for i in range(k)]
                    if all(t.endswith(b'\0') and t.count(b'\0')==1 for t in strs):
                        res.append((p,8+T+S,[t[:-1] for t in strs])); p+=8+T+S; continue
        p+=1
    return res
