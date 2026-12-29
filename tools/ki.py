"""Forms of Ki done by a kios somewhere else, as if they were typed at its shell: this is how a program there, a driver too, is written and changed while it runs.
  python3 tools/ki.py ADDRESS[:PORT] TOKENFILE PATH=FILE ...       the file FILE of this machine becomes the file PATH (/fw/a.bin) there
  python3 tools/ki.py ADDRESS[:PORT] TOKENFILE [FILE.ki ...]      the forms of the files, or of the standard input, one after another; what kios says of each.
  python3 tools/ki.py ADDRESS[:PORT] TOKENFILE now                 what the machine is at: its processors, the forms being done. The kernel says it, also when the shell does not answer
  python3 tools/ki.py ADDRESS[:PORT] TOKENFILE stop                the forms that are being done are ended
It stops at the first that is refused (code 1). The token is the owner's (door.ki: POST /ki); https://ADDRESS goes by TLS and does not check whose certificate it is."""
import re, ssl, sys, urllib.request
def forms(t):
    i, n = 0, len(t)
    while i < n:
        if t[i] == ';': i = (t.find('\n', i) + 1) or n
        elif t[i] != '(': i += 1
        else:
            j, d = i, 0
            while j < n:
                if t[j] == '"':
                    j += 1
                    while j < n and t[j] != '"': j += 2 if t[j] == '\\' else 1
                elif t[j] == ';': j = t.find('\n', j) if '\n' in t[j:] else n
                elif t[j] == '(': d += 1
                elif t[j] == ')':
                    d -= 1
                    if d == 0: break
                j += 1
            yield t[i:j + 1]; i = j + 1
if len(sys.argv) < 3: sys.exit(__doc__)
at = sys.argv[1] if '://' in sys.argv[1] else 'http://' + sys.argv[1]; token = open(sys.argv[2]).read().strip()
if sys.argv[3:] in (['now'], ['stop']):
    q = urllib.request.Request(at + '/sys', data=b'{"do":"%s"}' % sys.argv[3].encode(), headers={'Authorization': 'Bearer ' + token})
    print(urllib.request.urlopen(q, timeout=20, context=ssl._create_unverified_context()).read().decode(errors='replace').strip()); sys.exit()
def parts(path, d):
    for i in range(0, max(len(d), 1), 24000):
        h = d[i:i + 24000].hex()
        yield '(region r (let ((p (new-arr r 64 (the u8 0))) (b (new-arr r %d (the u8 0)))) (do (let ((z (put-b p (put-s p 0 "%s") 0))) ()) (let ((n (hex-into b 0 "%s")) (fd (os-open p %d 384))) (if (> fd 1000000) 1 (let ((ok (do (let ((z (os-seek fd %d))) ()) (write-all fd b n)))) (do (os-close fd) (if ok 0 1))))))))' % (len(h) // 2 + 1, path, h, 65 if i else 577, i)
for name in sys.argv[3:] or ['-']:
    for f in parts(name.split('=')[0], open(name.split('=', 1)[1], 'rb').read()) if name[0] == '/' and '=' in name else forms(sys.stdin.read() if name == '-' else open(name).read()):
        if f.startswith('(import '): continue           # everything is there already
        q = urllib.request.Request(at + '/ki', data=f.encode(), headers={'Authorization': 'Bearer ' + token})
        try: a = urllib.request.urlopen(q, timeout=620, context=ssl._create_unverified_context()).read().decode(errors='replace').strip()
        except urllib.error.HTTPError as e: sys.exit('%d %s' % (e.code, e.read().decode(errors='replace').strip()))
        m = re.match(r'\((?:publish \()?def\w+ ([^\s()]+)', f); print((m[1] + ': ' if m else '> ' + f[:100].replace('\n', ' ') + '\n') + a, flush=True)
        if f.startswith('(region r (let ((p (new-arr r 64 ') and a != '= 0': sys.exit('the file was not written')
        if a.startswith('(rejected') or 'fault: ' in a or 'stopped: ' in a: sys.exit(1)
