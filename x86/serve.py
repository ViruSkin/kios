#!/usr/bin/env python3
"""Serve kios to machines of the local network that run it already (update.ki): GET /kios.up is out/x86/kios.efi with its version and
signature before it, made again whenever that file is another. No model in it: the machine keeps the one it has;
GET /models/NAME.gguf gives one of the directory MODELS.
GATE="HOST=ADDRESS:PORT ..." opens a way too: a connection to the same port that begins TLS for HOST (its SNI) is passed on to ADDRESS:PORT as it is,
for those of GATE_FROM only (addresses with commas; 192.168.1.20 by default). So kios reaches a gateway that only this machine sees, and nothing is
read here: the TLS is between kios and the gateway. In kios: (thinker "NAME https://HOST/... THIS-MACHINE:PORT")
TOKEN=FILE (the owner's token): a kios that calls here (reach.ki) is worked on as if its door were here: POST /ki with the token and a form is what
its own door answers to (tools/ki.py THIS-MACHINE:PORT FILE ...). One form at a time, by the order they come in.
  python3 x86/serve.py [ADDRESS [PORT]]        127.0.0.1 and 8070 by default; on the machine: (update "http://ADDRESS:PORT/kios.up")"""
import hashlib, hmac, http.server, os, re, socket, struct, subprocess, sys, threading, time
here = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
efi, pem = os.environ.get('EFI') or os.path.join(here, 'out/x86/kios.efi'), os.path.join(here, 'out/update.pem')
models = os.environ.get('MODELS')                                # a directory of *.gguf, GET /models/NAME.gguf
last = [None, b'']
def update():
    st = os.stat(efi); mark = (st.st_mtime_ns, st.st_size)
    if last[0] != mark:
        d = open(efi, 'rb').read()
        i = d.rindex(b'kiupdat1' + b'\x0a' + bytes(7))         # what pack.sh put in it: the version
        n = struct.unpack_from('<Q', d, i + 8)[0]; ver = int(d[i + 32:i + 32 + n])
        head = b'kiupdat1' + struct.pack('<QQ', ver, len(d)) + hashlib.sha256(d).digest()
        sig = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', pem], input=head, capture_output=True, check=True).stdout
        last[:] = [mark, (head + struct.pack('<Q', len(sig)) + sig).ljust(256, b'\0') + d]
        print('version', ver, len(d), 'bytes', flush=True)
    return last[1]
token = open(os.environ['TOKEN']).read().strip().encode() if os.environ.get('TOKEN') else b''; key = hashlib.sha256(token).hexdigest().encode()
def sign(nonce, who, b): return hmac.new(key, nonce + who + b, 'sha256').hexdigest().encode()
class Way:
    """the forms on their way to the kios that calls here: [form, the nonce it went out for, what came of it]"""
    def __init__(self): self.go = threading.Condition(); self.forms = []; self.seen = 0; self.old = set()
    def ask(self, form, s):
        f = [form, None, None]
        with self.go:
            self.forms.append(f); self.go.notify_all(); self.go.wait_for(lambda: f[2] is not None, s)
            if f in self.forms: self.forms.remove(f)
            return f[2]
    def next(self, nonce, last, came):
        with self.go:
            if nonce in self.old: return None                   # said once already: not from kios
            self.old.add(nonce); self.seen = time.time()
            for f in self.forms:
                if f[1] == last: f[2] = came; self.forms.remove(f); self.go.notify_all(); break
            if not self.go.wait_for(lambda: self.forms, 20): return b''
            self.seen = time.time(); self.forms[0][1] = nonce; return self.forms[0][0]
way = Way()
class H(http.server.BaseHTTPRequestHandler):
    def say(self, st, b, type='text/plain; charset=utf-8'):
        self.send_response(st); self.send_header('Content-Type', type); self.send_header('Content-Length', str(len(b))); self.send_header('Connection', 'close'); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0)
        if not token or self.path not in ('/next', '/ki') or not 0 < n <= 1 << 21: return self.say(404, b'')
        if self.path == '/ki' and not hmac.compare_digest((self.headers.get('Authorization') or '').encode(), b'Bearer ' + token): return self.say(401, b'who are you?\n')
        b = self.rfile.read(n)
        if self.path == '/ki':
            if time.time() - way.seen > 700: return self.say(503, b'no kios has called here\n')
            a = way.ask(b, 600); return self.say(200, a) if a is not None else self.say(504, b'kios does not answer\n')
        if n < 128 or not hmac.compare_digest(b[32:96], sign(b[:32], b'k', b[96:])): return self.say(403, b'')
        f = way.next(b[:32], b[96:128], b[128:])
        self.say(200, sign(b[:32], b'o', f) + f) if f else self.say(204 if f == b'' else 403, b'')
    def do_GET(self):
        if self.path.startswith('/models/') and models:         # a model for (model-get URL)
            p = os.path.join(models, os.path.basename(self.path))
            if not os.path.isfile(p): return self.send_error(404)
            with open(p, 'rb') as f:
                self.send_response(200); self.send_header('Content-Length', str(os.fstat(f.fileno()).st_size)); self.send_header('Connection', 'close'); self.end_headers()
                try: self.connection.sendfile(f)
                except OSError: pass
            return
        if self.path != '/kios.up': return self.send_error(404)
        b = update(); self.send_response(200); self.send_header('Content-Length', str(len(b))); self.send_header('Connection', 'close'); self.end_headers()
        try: self.wfile.write(b)
        except OSError: pass                                    # it has seen the version: nothing new
    def log_message(self, f, *a): print(self.client_address[0], f % a, flush=True)
gates = dict(x.split('=', 1) for x in os.environ.get('GATE', '').split()); gate_from = os.environ.get('GATE_FROM', '192.168.1.20').split(',')
def sni(b):
    """the host a ClientHello names; None if it is none, '' if there is more to come"""
    if len(b) < 5: return ''
    if b[0] != 22: return None
    if len(b) < 5 + int.from_bytes(b[3:5], 'big'): return ''
    try:
        p = 43; p += 1 + b[p]; p += 2 + int.from_bytes(b[p:p + 2], 'big'); p += 1 + b[p]; end = p + 2 + int.from_bytes(b[p:p + 2], 'big'); p += 2
        while p < end:
            t, n = struct.unpack_from('>HH', b, p); p += 4
            if t == 0: return b[p + 5:p + 5 + int.from_bytes(b[p + 3:p + 5], 'big')].decode()
            p += n
    except (IndexError, struct.error, UnicodeDecodeError): pass
    return None
def pump(a, b):
    try:
        while (d := a.recv(65536)): b.sendall(d)
    except OSError: pass
    try: b.shutdown(socket.SHUT_WR)
    except OSError: pass
class S(http.server.ThreadingHTTPServer):
    def finish_request(self, c, who):
        c.settimeout(20)
        try: first = c.recv(1, socket.MSG_PEEK)
        except OSError: return
        if first != b'\x16': c.settimeout(None); return super().finish_request(c, who)
        b = c.recv(65536)
        while (h := sni(b)) == '' and len(b) < 65536 and (d := c.recv(65536)): b += d
        if who[0] not in gate_from or h not in gates: return print(who[0], 'no way to', h, flush=True)
        at, port = gates[h].rsplit(':', 1)
        with socket.create_connection((at, int(port)), 10) as g:
            print(who[0], '->', h, flush=True); c.settimeout(900); g.settimeout(900); g.sendall(b)
            t = threading.Thread(target=pump, args=(c, g), daemon=True); t.start(); pump(g, c); t.join(900)
if __name__ == '__main__':
    S((sys.argv[1] if len(sys.argv) > 1 else '127.0.0.1', int(sys.argv[2]) if len(sys.argv) > 2 else 8070), H).serve_forever()
