#!/usr/bin/env python3
"""The key of a Wi-Fi network for a kios: python3 tools/wifi.py ADDRESS TOKENFILE NETWORK
or for a stick that is to enter the network by itself (WIFI=1 sh x86/live.sh): python3 tools/wifi.py NETWORK

It asks for the password (nothing is shown), and works out of it and the name the key of WPA2 (PBKDF2, 4096 rounds). Only that key, never the password, goes to
the kios, into /key/wifi/net, which only its service wifi can read: the 32 bytes of the key, then the name; nothing is kept on this machine.
With NETWORK alone it is written to out/wifi.key, for its owner alone to read, and nothing is sent. Whoever has the key can enter that network, and the way to a
kios at http:// is not encrypted: to be done in a network of one's own."""
import getpass, hashlib, os, subprocess, sys, tempfile

if len(sys.argv) not in (2, 4): sys.exit(__doc__)
name = sys.argv[-1].encode()
word = getpass.getpass(f"Password of {sys.argv[-1]}: ").encode()
if not 1 <= len(name) <= 32 or not 8 <= len(word) <= 63: sys.exit("a name has 1 to 32 bytes, a password 8 to 63")
key = hashlib.pbkdf2_hmac("sha1", word, name, 4096, 32)
if len(sys.argv) == 2:
    at = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "wifi.key")
    if os.path.exists(at): os.remove(at)
    with os.fdopen(os.open(at, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f: f.write(key + name)
    print("the key is in out/wifi.key"); sys.exit()
with tempfile.NamedTemporaryFile(dir=os.environ.get("XDG_RUNTIME_DIR")) as f:       # in memory, readable by its owner only, gone at the end
    f.write(key + name); f.flush()
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ki.py"), sys.argv[1], sys.argv[2], "/key/wifi/net=" + f.name], stdout=subprocess.DEVNULL)
print("the key is in the kios" if r.returncode == 0 else "the kios did not take it")
sys.exit(r.returncode)
