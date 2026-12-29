"""The console of the server through its BMC: type forms, print what kios said. Nothing is left running.
  python3 tools/console.py FILE        FILE: a line SECONDS|FORM for each form, as for try.py; the password of the BMC: BMC_PASS (ADMIN by default)
A form that holds a secret does not belong here: the console echoes it."""
import os, pty, re, select, subprocess, sys, time
B = ['ipmitool', '-I', 'lanplus', '-H', os.environ['BMC'], '-U', os.environ.get('BMC_USER', 'ADMIN'), '-E', 'sol']
env = dict(os.environ, IPMI_PASSWORD=os.environ.get('BMC_PASS', 'ADMIN'))
subprocess.run(B + ['deactivate'], env=env, capture_output=True)
m, s = pty.openpty(); p = subprocess.Popen(B + ['activate'], stdin=s, stdout=s, stderr=s, env=env, start_new_session=True); os.close(s)
out = b''
def read(t):
    global out
    end = time.time() + t
    while time.time() < end:
        if select.select([m], [], [], 0.2)[0]:
            try: out += os.read(m, 65536)
            except OSError: return
try:
    read(4)
    for l in open(sys.argv[1]).read().split('\n'):
        if not l.strip(): continue
        n, f = l.split('|', 1)
        for i in range(0, len(f.encode()), 8): os.write(m, f.encode()[i:i + 8]); read(0.03)   # a serial line: not all at once
        os.write(m, b'\r'); read(float(n))
finally:
    p.terminate(); p.wait(); subprocess.run(B + ['deactivate'], env=env, capture_output=True)
print(re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', out.decode(errors='replace')))
