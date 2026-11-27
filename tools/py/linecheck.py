import json, struct, re, glob, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W_ = os.path.join(ROOT, 'work')
x = open(os.path.join(W_, 'ff807685.bin'), 'rb').read()
p = 0x34139
s = struct.unpack_from('<I', x, p)[0]
b = x[p + 4:p + 4 + s]
n = (s - 16) // 20
W = {}
for i in range(n):
    c, u0, v0, u1, v1 = struct.unpack_from('<I4f', b, 12 + i * 20)
    W[c] = (u1 - u0) * 256
CODE = re.compile(r'\\[^\\]*\\')


def width(line):
    line = CODE.sub('', line)
    t = 0
    for ch in line:
        o = ord(ch)
        if o >= 0xac00:
            t += 20
        else:
            t += W.get(o, 10)
    return t


def load():
    en = json.load(open(os.path.join(W_, 'en_unique.json'), encoding='utf-8'))
    ko = {}
    for f in sorted(glob.glob(os.path.join(W_, 'tr', 'ko_?.json'))):
        ko.update(json.load(open(f, encoding='utf-8')))
    return en, ko


if __name__ == '__main__':
    en, ko = load()
    over = []
    for i, e in enumerate(en):
        k = ko.get(str(i))
        if not k:
            continue
        ew = max(width(l) for l in e.split('\r\n'))
        kw = max(width(l) for l in k.split('\r\n'))
        if kw > ew * 1.08 and kw > 150:
            over.append((kw - ew, i, ew, kw))
    over.sort(reverse=True)
    print(len(over))
    for d, i, ew, kw in over[:int(sys.argv[1]) if len(sys.argv) > 1 else 20]:
        print(i, int(ew), int(kw), repr(en[i])[:90], '=>', repr(ko[str(i)])[:110])


def cat(e):
    if r'\p14' in e or r'\p12' in e: return 'dlg'
    return 'other'


def report2():
    en, ko = load()
    mx = {}
    for e in en:
        c = cat(e)
        mx[c] = max(mx.get(c, 0), max(width(l) for l in e.split('\r\n')))
    print(mx)
    bad = []
    for i, e in enumerate(en):
        k = ko.get(str(i))
        if not k: continue
        kw = max(width(l) for l in k.split('\r\n'))
        ew = max(width(l) for l in e.split('\r\n'))
        if cat(e) == 'dlg' and kw > 470: bad.append(i)
        elif cat(e) == 'other' and kw > max(ew * 1.25, ew + 60) and kw > 120: bad.append(i)
    return bad
