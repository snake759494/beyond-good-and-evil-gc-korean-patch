"""python extract.py -> work/en_unique.json
sally.bf 안의 fd2*.bin 텍스트 스트림에서 문자열 블록을 찾아, 처음 나온 순서대로 중복 없이 모읍니다.
번역 파일(text/ko_*.json)의 번호는 이 목록의 순서입니다."""
import sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from bf import BF
import txt
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W=os.path.join(ROOT,'work')
b=BF(os.path.join(W,'ext','files','sally.bf'))
seen={};out=[]
for i,p in enumerate(b.paths):
    nm=p.split('/')[-1]
    if not(nm.startswith('fd2') and nm.endswith('.bin')): continue
    x=b''.join(txt.chunks(b.read(i)))
    for o,l,strs in txt.find_blocks(x):
        for s in strs:
            if s not in seen:
                seen[s]=1;out.append(s.decode('latin1'))
dst=os.path.join(W,sys.argv[1] if len(sys.argv)>1 else 'en_unique.json')
json.dump(out,open(dst,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
print(len(out),dst)
