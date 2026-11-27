"""Save-scum fight bot. python bot.py <seconds> <outdir> [mode]
Reads hearts (yellow pixels) from Dolphin screenshots; saves state (L3) when healthy,
reloads (R3) when nearly dead or on a dark game-over screen. Keeps every screenshot."""
import sys, os, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emu
from PIL import Image, ImageStat
dur = float(sys.argv[1]); out = sys.argv[2]; mode = sys.argv[3] if len(sys.argv) > 3 else 'fight'
os.makedirs(out, exist_ok=True)
k = len(os.listdir(out)); t0 = time.time(); last_save = 0; dark = 0
log = open(os.path.join(out, 'log.txt'), 'a')


def health(im):
    return sum(1 for x in range(95, 150, 2) for y in range(75, 110, 2)
               if (lambda p: p[0] > 180 and p[1] > 160 and p[2] < 120)(im.getpixel((x, y))))


def act():
    a, b = random.uniform(-1, 1), random.uniform(-1, 1)
    r = random.random()
    if mode == 'walk':
        return ["stick %.2f 1" % random.uniform(-.5, .5), "wait 1.2", "press cross 0.1", "stick 0 0"]
    if r < 0.25:
        return ["press triangle 0.1", "wait 0.6"] + ["press cross 0.08", "wait 0.1"] * 8
    if r < 0.55:
        return ["stick %.2f %.2f" % (a, b), "wait 0.4", "stick 0 0", "press cross 0.1", "press cross 0.1", "press cross 0.1"]
    if r < 0.9:
        return ["stick %.2f %.2f" % (a, b), "wait 0.3", "stick 0 0", "press cross 1.8"]
    return ["stick %.2f %.2f" % (a, b), "wait 0.8", "stick 0 0"]


while time.time() - t0 < dur:
    try:
        emu.cmd(act())
        p = os.path.join(out, '%05d.png' % k); emu.shot(p); k += 1
        im = Image.open(p).convert('RGB')
        h = health(im); lum = ImageStat.Stat(im.convert('L')).mean[0]
        dark = dark + 1 if lum < 12 else 0
        now = time.time()
        if h >= 30 and now - last_save > 15:
            emu.cmd(["down l3", "wait 0.5", "up l3", "wait 1.5"]); last_save = now; ev = 'save'
        elif (0 < h < 10) or dark >= 4:
            emu.cmd(["down r3", "wait 0.5", "up r3", "wait 2"]); dark = 0; ev = 'load'
        else:
            ev = ''
        log.write('%05d h=%d lum=%.0f %s\n' % (k - 1, h, lum, ev)); log.flush()
    except Exception as e:
        log.write('err %r\n' % e); log.flush(); time.sleep(2)
