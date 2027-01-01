#!/bin/sh
# out/x86/kios.efi (or OUT) of what x86/build.sh made: boot.s of Ki, the kernel, kic, the library (or LIB), the roots of trust and the
# model MODEL, if one is named; its version (VERSION, the time in seconds by default) and the key its next version is to be signed
# with; HW=1: its programs may be drivers of devices (hw.ki); FILES: files it has, NAME=PATH ...; SERVICES: the services it begins with, (service NAME ...) forms (out/update.pem, made here if it is not there: whoever has it can replace the system)
set -e
cd "$(dirname "$0")/.."
kilang=${KILANG:-../kilang}
out=${OUT:-out/x86/kios.efi}
pack=$(realpath "$(mktemp "$out.XXXXXX")"); trap 'rm "$pack"' EXIT
[ -f out/update.pem ] || (umask 077; openssl ecparam -name prime256v1 -genkey -noout -out out/update.pem)
openssl ec -in out/update.pem -pubout -outform DER -out out/update.der 2> /dev/null
python3 - ${MODEL:+"$(realpath "$MODEL")"} > "$pack" <<'P'
import os, struct, sys, time
ver = (os.environ.get("VERSION") or str(int(time.time()))).encode(); key = open("out/update.der", "rb").read()
f = [(0xC2000000, open("out/x86/kic", "rb").read()), (0xC2400000, open(os.environ.get("LIB") or "out/x86/lib.kil", "rb").read()), (0xC2380000, open("out/roots.bin", "rb").read()),
     (0xC2F80000, b"kiupdat1" + struct.pack("<QQQ", len(ver), len(key), int(bool(os.environ.get("HW")))) + ver.ljust(32, b"\0") + key)]
if os.environ.get("SERVICES"): s = os.environ["SERVICES"].encode() + b"\n"; f.append((0xC2F81000, b"kiservs1" + struct.pack("<Q", len(s)) + s))
if os.environ.get("FILES"):     # NAME=PATH ...: files it begins with, read only but for keys (first-files in kernel/x86/over.ki)
    g = [x.split("=", 1) for x in os.environ["FILES"].split()]; h, d = b"kifiles1" + struct.pack("<Q", len(g)), b""
    for n, p in g: c = open(p, "rb").read(); h += n.encode().ljust(64, b"\0") + struct.pack("<QQ", 4096 + len(d), len(c)); d += c + bytes(-len(c) % 4096)
    if len(d) > 1044480 or len(g) > 16 or any(len(n) > 60 for n, p in g): sys.exit("FILES: 16 of them, 1 MiB in all")
    f.append((0xC2D00000, h.ljust(4096, b"\0") + d))
# what needs no place of its own stays in the image (to: 0; pack-part in kernel/x86/over.ki): a page with its mark and its bytes, then it: the texts of the library and of the kernel, and what kic kept of it, for (lib DEF ...) and (kernel DEF ...)
for m, p in ((b"kilibsrc", "out/lib.ki"), (b"kikernel", "out/x86/kernel.ki"), (b"kikeptkt", "out/x86/kernel.kept")): d = open(p, "rb").read(); f.append((0, (m + struct.pack("<Q", len(d))).ljust(4096, b"\0") + d))
if len(sys.argv) > 1:
    m = open(sys.argv[1], "rb").read()
    n = os.path.basename(sys.argv[1]).encode()
    f += [(0xC3FFF000, b"kimodel1" + struct.pack("<Q", len(m)) + (n if len(n) < 55 else n[:50] + b".gguf"[-5:]) + b"\0"), (0x100000000, m)]
g = sorted((to, to + len(d)) for to, d in f if to)
for (a, b), (c, d) in zip(g, g[1:]):
    if b > c: sys.exit("what goes to %#x in the memory of the system has outgrown its place: %#x is taken" % (a, c))
head, body, at = b"kipack01" + struct.pack("<Q", len(f)), b"", 4096
for to, d in f:
    d += bytes(-len(d) % 4096)
    head += struct.pack("<QQQ", to, at, len(d)); at += len(d)
o = sys.stdout.buffer
o.write(head + bytes(4096 - len(head)))
for to, d in f: o.write(d + bytes(-len(d) % 4096))
P
python3 x86/boot.py "$kilang/examples/x86" out/x86/boot
KERNEL=out/x86/kernel PACK=$pack sh out/x86/boot/build.sh - "$out"
