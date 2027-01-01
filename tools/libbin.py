# libbin.py LIB.kil LIB.ki OUT [KERNEL.ki]: the library as a system has it at 0xC2400000: what kic made of it, from the next page on "kilibsrc" and how long its text is, a page later the text (/lib.ki), so that kios can compile it again itself: (lib DEF ...). The text of the kernel, if it is given, the same way behind it, from "kikernel" on: (kernel DEF ...).
import struct, sys
a, b = open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()
d = a + bytes(-len(a) % 4096) + (b"kilibsrc" + struct.pack("<Q", len(b))).ljust(4096, b"\0") + b
if len(sys.argv) > 4: c = open(sys.argv[4], "rb").read(); d += bytes(-len(d) % 4096) + (b"kikernel" + struct.pack("<Q", len(c))).ljust(4096, b"\0") + c
if len(sys.argv) > 5: c = open(sys.argv[5], "rb").read(); d += bytes(-len(d) % 4096) + (b"kikeptkt" + struct.pack("<Q", len(c))).ljust(4096, b"\0") + c    # what kic kept of it (kic ... again)
if len(d) > 9437184: sys.exit("the library and its text have outgrown their place (9 MiB from 0xC2400000; FILES of x86/pack.sh begin there)")
open(sys.argv[3], "wb").write(d)
