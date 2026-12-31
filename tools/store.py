"""A file into the store of a kios (big files on its disk: models, tables; docs/hardware.md), or a look whether one is there as it is here:
  python3 tools/store.py ADDRESS TOKENFILE FILE [NAME]"""
import os, socket, struct, sys, time
if len(sys.argv) < 4: sys.exit(__doc__)
ip, token, path = sys.argv[1], open(sys.argv[2]).read().strip().encode(), sys.argv[3]; name = (sys.argv[4] if len(sys.argv) > 4 else os.path.basename(path)).encode(); n = os.path.getsize(path)
if len(name) > 783264: sys.exit("the name does not go into one list of the store (783264 bytes)")
long = len(name) > 95      # a longer one goes behind the head
c = socket.create_connection((ip, 8090), 10); c.settimeout(60); t = last = time.time(); k = 0
c.sendall(token.ljust(200, b"\0") + (b"" if long else name).ljust(96, b"\0") + struct.pack("<QQ", n, len(name) if long else 0).ljust(216, b"\0") + (name if long else b""))
try:
    with open(path, "rb") as f:
        while d := f.read(1 << 20):
            c.sendall(d); k += len(d)
            if time.time() - last > 15: last = time.time(); print("%.1f of %.1f GB, %.0f MB/s" % (k / 1e9, n / 1e9, k / 1e6 / (last - t)), flush=True)
except OSError as e: print("cut off after %d bytes: %s" % (k, e))
a = c.recv(200).decode().strip(); print("%s: %d bytes, %.0f s, %.0f MB/s: %s" % (name.decode(), n, time.time() - t, n / 1e6 / (time.time() - t), a or "no answer")); sys.exit(a != "ok")
