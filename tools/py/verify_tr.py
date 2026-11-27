import json, glob, re, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = os.path.join(ROOT, 'work')
en = json.load(open(os.path.join(W, 'en_unique.json'), encoding='utf-8'))
ko = {}
for f in glob.glob(os.path.join(W, 'tr', 'ko_?.json')):
    ko.update(json.load(open(f, encoding='utf-8')))
C = re.compile(r'\\[^\\]*\\')
bad = [k for k in ko if C.findall(en[int(k)]) != C.findall(ko[k])]
print('code mismatch', len(bad), bad[:30])
for k in bad[:30]:
    print(k, repr(en[int(k)])[:100], '=>', repr(ko[k])[:100])
print(repr(ko['2710']), repr(ko['2297']))
nonks = [(k, c) for k, v in ko.items() for c in v if ord(c) > 0x7f and not (0xac00 <= ord(c) <= 0xd7a3)]
print('nonks', nonks[:10])
