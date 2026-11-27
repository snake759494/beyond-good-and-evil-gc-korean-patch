import struct, sys, os, collections
class BF:
    def __init__(s, path):
        s.path=path; f=open(path,'rb'); s.f=f
        h=f.read(0x44)
        s.nfiles=struct.unpack_from('<I',h,8)[0]
        s.maxf=struct.unpack_from('<I',h,0x40)[0]+1
        f.seek(0x44); t=f.read(s.maxf*8)
        s.ent=[struct.unpack_from('<II',t,i*8) for i in range(s.nfiles)]
        s.fi_off=0x44+s.maxf*8
        f.seek(s.fi_off); fi=f.read(s.maxf*84)
        s.info=[]
        for i in range(s.nfiles):
            sz,nx,pv,d,tm=struct.unpack_from('<IiiiI',fi,i*84)
            nm=fi[i*84+20:i*84+84].split(b'\0')[0].decode('latin1')
            s.info.append((sz,d,nm))
        s.di_off=s.fi_off+s.maxf*84
        f.seek(s.di_off); dd=f.read(0x400000)
        s.dirs={}
        def gd(i):
            if i<0: return ''
            if i in s.dirs: return s.dirs[i]
            ff,fs,nx,pv,par=struct.unpack_from('<iiiii',dd,i*84)
            nm=dd[i*84+20:i*84+84].split(b'\0')[0].decode('latin1')
            p=(gd(par)+'/' if par>=0 else '')+nm
            s.dirs[i]=p; return p
        s.paths=[gd(d)+'/'+nm for sz,d,nm in s.info]
    def read(s,i):
        off,key=s.ent[i]; s.f.seek(off); sz=struct.unpack('<I',s.f.read(4))[0]; return s.f.read(sz)
if __name__=='__main__':
    b=BF(sys.argv[1])
    for i,p in enumerate(b.paths): print(i,'%08x'%b.ent[i][1],'%08x'%b.ent[i][0],b.info[i][0],p)
