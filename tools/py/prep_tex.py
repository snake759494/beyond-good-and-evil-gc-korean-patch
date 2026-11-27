"""python prep_tex.py -> work/tgt/<hash>.bin/.pal
원본 sally.bf의 ff8 스트림에서 한글로 다시 그릴 텍스처의 픽셀 레코드와 팔레트를 꺼냅니다.
hash = 픽셀 레코드 전체의 MD5 앞 10자리(texdump.py와 같음)."""
import sys,os,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bf import BF
import txt,teximg
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W=os.path.join(ROOT,'work');OUT=os.path.join(W,'tgt');os.makedirs(OUT,exist_ok=True)
WANT={'f71eaf1183','8f39c3451b','39eb33a7b8','9fa7601c66'}
b=BF(os.path.join(W,'ext','files','sally.bf'));got=set()
for i,p in enumerate(b.paths):
    nm=p.split('/')[-1]
    if not(nm.startswith('ff8') and nm.endswith('.bin')): continue
    r=teximg.parse(b''.join(txt.chunks(b.read(i))))
    for t in r or []:
        h=hashlib.md5(t['data']).hexdigest()[:10]
        if h in WANT and h not in got and t['pals'] and t['pals'][0]:
            open(os.path.join(OUT,h+'.bin'),'wb').write(t['data']);open(os.path.join(OUT,h+'.pal'),'wb').write(t['pals'][0]);got.add(h)
print(sorted(got),sorted(WANT-got))
