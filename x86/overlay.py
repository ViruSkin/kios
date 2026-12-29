# overlay.py BASE OVER MODULE..: the modules, then BASE with each definition OVER has too replaced by it; a definition of OVER of a new
# name goes before the next that replaces one. What the modules define already is left out of BASE.
import re, sys
def forms(path):
    """[name or None, text] of each piece of the file: a definition, or what is between two."""
    t = open(path).read(); out = []; i = last = 0
    for m in re.finditer(r"(?m)^\(publish \((?:defn|deftype|defspec|deflemma|extern) ([^\s()]+)", t):
        if m.start() < last: continue
        d = st = 0; j = m.start()
        while True:
            c = t[j]
            if st == 1:
                if c == "\\": j += 1
                elif c == '"': st = 0
            elif st == 2: st = 0 if c == "\n" else 2
            elif c == '"': st = 1
            elif c == ";": st = 2
            elif c == "(": d += 1
            elif c == ")":
                d -= 1
                if d == 0: break
            j += 1
        out.append((None, t[last:m.start()])); out.append((m.group(1), t[m.start():j + 1])); last = j + 1
    return out + [(None, t[last:])]
base, over, mods = forms(sys.argv[1]), forms(sys.argv[2]), [f for p in sys.argv[3:] for f in forms(p)]
have = {n for n, _ in base if n}; seen = set(); text = []
for n, t in mods:
    if n is None: t = re.sub(r"(?m)^\(import .*\)$", "", t)
    elif n in seen: continue
    seen.add(n); text.append(t)
take, wait = {}, ""
for n, t in over:
    if n is None: continue
    if n in have: take[n] = wait + t; wait = ""
    else: wait += t + "\n"
assert not wait
for n, t in base:
    if n in take: t = take.pop(n)
    elif n in seen: t = ""
    text.append(t)
sys.stdout.write("\n".join(text))
