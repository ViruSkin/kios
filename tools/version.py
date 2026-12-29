"""out/kernel.ki: kernel/kernel.ki that knows its version, of the file VERSION, and that of the Ki it is built with (the README there).
  python3 tools/version.py KILANG        build.sh runs it. What the kernel says of it: its first line at the start, (machine)"""
import re, sys
ki = re.search(r"(?m)^Version (\d+\.\d+\.\d+)", open(sys.argv[1] + "/README.md").read())
text = open("kernel/kernel.ki").read(); mark = ':body "not released"'
if text.count(mark) != 1: sys.exit("kernel/kernel.ki: the function release is not as tools/version.py wants it")
open("out/kernel.ki", "w").write(text.replace(mark, ':body "%s, written in Ki %s"' % (open("VERSION").read().strip(), ki[1] if ki else "(version unknown)")))
