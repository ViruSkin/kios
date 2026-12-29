"""A new system into a kios that runs, over the network, without a stick and without the firmware (x86-64):
  python3 tools/update.py ADDRESS[:PORT] TOKENFILE IMAGE.efi       the image of x86/pack.sh or x86/live.sh made for that machine; signed here with out/update.pem
It is brought to the door (POST /next) and started in the place of the one that runs. When it answers in the network and its shell does what it is told,
it is kept: the machine starts with it from then on. If it does not come up, faults or hangs, the one before it is back after 180 s at most, with its world.
Code 0: the new one runs and is kept. 1: it was not taken, or the old one is back. 2: nobody answers any more."""
import hashlib, os, struct, subprocess, sys, time, urllib.error, urllib.request
if len(sys.argv) != 4: sys.exit(__doc__)
at = sys.argv[1] if '://' in sys.argv[1] else 'http://' + sys.argv[1]; token = open(sys.argv[2]).read().strip()
pem = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../out/update.pem')
def ask(path, data, s):
    try: return urllib.request.urlopen(urllib.request.Request(at + path, data=data, headers={'Authorization': 'Bearer ' + token}), timeout=s).read().decode(errors='replace').strip()
    except urllib.error.HTTPError as e: return '%d %s' % (e.code, e.read().decode(errors='replace').strip())
    except OSError: return ''
def version():
    a = ask('/ki', b'(version)', 40)
    return int(a.split('=')[-1]) if a.startswith('= ') and a[2:].isdigit() else 0
d = open(sys.argv[3], 'rb').read(); i = d.rindex(b'kiupdat1' + b'\x0a' + bytes(7))
n = struct.unpack_from('<Q', d, i + 8)[0]; new = int(d[i + 32:i + 32 + n])
head = b'kiupdat1' + struct.pack('<QQ', new, len(d)) + hashlib.sha256(d).digest()
sig = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', pem], input=head, capture_output=True, check=True).stdout
old = version(); print('runs:', old, ' new:', new, flush=True)
if not old: sys.exit('the shell of ' + at + ' does not answer')
if old == new: print('that is the one that runs'); sys.exit(0)
t = time.time(); a = ask('/next', (head + struct.pack('<Q', len(sig)) + sig).ljust(256, b'\0') + d, 600)
print('%.1f s: %s' % (time.time() - t, a or 'no answer'), flush=True)
if not a.startswith('ok'): sys.exit(1)
ask('/ki', b'(restart)', 5); t = time.time()
while time.time() - t < 420:
    time.sleep(2)
    if 'ok' not in ask('/health', None, 3): continue
    v = version()
    if v == new: print('%.0f s: the new one answers;' % (time.time() - t), ask('/ki', b'(keep)', 120), flush=True); ask('/ki', b'(rm "/kios.try")', 40); sys.exit(0)
    if v == old and time.time() - t > 15: print('%.0f s: the old one runs: the new one failed' % (time.time() - t)); sys.exit(1)
print('nobody answers'); sys.exit(2)
