"""Long-running play driver. python play.py <mode> <seconds> <outdir>
mode fight: random move + attacks/charges; walk: hold stick forward with occasional A.
Saves a screenshot every ~6s to outdir/NNNN.png"""
import sys, os, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import emu
mode, dur, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
os.makedirs(out, exist_ok=True)
t0 = time.time(); k = len(os.listdir(out)); last = 0
while time.time() - t0 < dur:
    if mode == 'fight':
        a, b = random.uniform(-1, 1), random.uniform(-1, 1)
        r = random.random()
        if r < 0.4:
            cmds = ["stick %.2f %.2f" % (a, b), "wait 0.5", "stick 0 0", "press cross 0.1", "press cross 0.1", "press cross 0.1"]
        elif r < 0.8:
            cmds = ["stick %.2f %.2f" % (a, b), "wait 0.3", "stick 0 0", "press cross 2.0"]
        else:
            cmds = ["press triangle 0.1", "press cross 0.1", "wait 0.5"]
    else:
        a = random.uniform(-0.6, 0.6)
        cmds = ["stick %.2f 1" % a, "wait 1.5", "press cross 0.1", "stick 0 0"]
    try:
        emu.cmd(cmds)
    except Exception:
        time.sleep(2)
    if time.time() - last > 6:
        try:
            emu.shot(os.path.join(out, '%04d.png' % k)); k += 1
        except Exception:
            pass
        last = time.time()
