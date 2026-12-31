# libbin.py LIB.kil LIB.ki OUT: the library as a system has it at 0xC2400000: what kic made of it, from the next page on "kilibsrc" and how long its text is, a page later the text (/lib.ki), so that kios can compile it again itself: (lib DEF ...).
import struct, sys
a, b = open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()
d = a + bytes(-len(a) % 4096) + (b"kilibsrc" + struct.pack("<Q", len(b))).ljust(4096, b"\0") + b
if len(d) > 9437184: sys.exit("the library and its text have outgrown their place (9 MiB from 0xC2400000; FILES of x86/pack.sh begin there)")
open(sys.argv[3], "wb").write(d)
