# libbin.py LIB.kil LIB.ki OUT: the library as a system has it at 0xC2400000: what kic made of it, from the next page on "kilibsrc" and how long its text is, a page later the text (/lib.ki), so that kios can compile it again itself: (lib DEF ...). On x86-64 the text is a part of the image instead (x86/pack.sh).
import struct, sys
a, b = open(sys.argv[1], "rb").read(), open(sys.argv[2], "rb").read()
d = a + bytes(-len(a) % 4096) + (b"kilibsrc" + struct.pack("<Q", len(b))).ljust(4096, b"\0") + b
open(sys.argv[3], "wb").write(d)
