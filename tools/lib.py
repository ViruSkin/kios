"""out/lib.ki: the library of every session, of the modules of kios, those of Ki and those of the programs on top (APP: directories with an app.json, docs/apps.md).
  python3 tools/lib.py KILANG [APP ...]        build.sh runs it. It writes too: out/app.services (what the image starts with), out/app.roots (more roots of trust)"""
import glob, json, os, re, sys
apps = [(d, json.load(open(os.path.join(d, "app.json")))) for d in sys.argv[2:]]
mods = "sys lib crypto util web float buf bytes fmt map vec json text list strs dict nums own-list kept sha base file ed25519 x25519 aead pk tcp hw cert tls http https fetch reach tlsd update live model spec agent jour store table object kind world door llama resident wg net gzip tl mtproto telegram wifi".split()
path_of = {os.path.basename(p)[:-3]: p for p in glob.glob("lib/*/*.ki")}; path_of.update(wifi="drivers/qca.ki", spec="out/spec.ki")      # where each lies: the order is that of mods
for d, a in apps:
    for m in a.get("modules", []):
        if m in mods: sys.exit("two modules are named " + m)
        mods.append(m); path_of[m] = os.path.join(d, m + ".ki")
ki = "float buf bytes fmt map vec json text list strs dict nums own-list kept sha base file ed25519 x25519 aead pk cert tls http https".split()      # modules of Ki itself (lib/ there), as they are but for their imports and what sys.ki has
texts, docs, externs = {}, {}, set()
for m in mods:
    path = sys.argv[1] + "/lib/" + m + ".ki" if m in ki else path_of[m]
    text = open(path).read()
    if m in ki: text = re.sub(r"(?m)^\(import .*\)$", "", text)
    # a call of the system is declared once
    if m in ki: text = re.sub(r"(?m)^\(publish \(extern (\S+) .*$", lambda x: "" if x[1] in externs else x[0], text)
    externs.update(re.findall(r"(?m)^\(publish \(extern (\S+) ", text))
    # a function of a library may be used as a value, so its :pre must be one that can be computed, of unsigned numbers (E-FN-PRE); without it the body checks itself
    if m in ki: text = re.sub(r"(?m)^ +:pre \(and \(>= \w+ -.*$\n", "", text)
    # its address the Wi-Fi card asks for as the kernel does (drivers/dhcp.ki), over its own nic-send and nic-recv
    if m == "wifi": text = text.replace(";;DHCP\n", re.sub(r"(?m)^\(import .*\)$|^\(publish \(defn say-ip .*$", "", open("drivers/dhcp.ki").read()))
    # a driver in the session has the functions of the kernel's (kernel/x86/pc.ki), which see the memory of devices through the window of kernel/x86/over.ki
    if m == "hw":
        pc = {x: y for y, x in re.findall(r"(?ms)^(\(publish \(defn ([^\s()]+).*?)(?=^\(publish|^; ----|\Z)", open("kernel/x86/pc.ki").read())}
        pc["pci-bar"] = re.sub(r"\(let \(\(v \(hw-call.*", "0))))\n", pc["pci-bar"])
        # the 20 ms it waits: so many looks at the device, as the clock would be one effect more than in the kernel
        w = "(let ((t (hw-time))) (loop () (if (< (-% (hw-time) t) 200000) (recur) ())))"
        if w not in pc["pci-wake"]: sys.exit("pci-wake of kernel/x86/pc.ki waits in another way now: see tools/lib.py")
        pc["pci-wake"] = pc["pci-wake"].replace(w, "(loop ((i (the u64 0))) (if (>= i 200000) () (let ((v (pr32 r))) (recur (+ i 1)))))")
        for x in "pr8 pr16 pr32 pr64 pw8 pw16 pw32 pw64 pwq say say-num say-digits info map-word acpi-find pci-ecam pci-find pci-real pci-bar pci-on pci-cap pci-wake".split():
            text += pc[x].replace("(+% 549755813888 a)", "(+% 18141941858304 a)").replace("1107300352", "18691696623616").replace("1107304448", "18691696627712")
    doc = []
    for line in text.splitlines():
        if not line.startswith(";") or re.match(r";+   ", line): break
        doc.append(line.lstrip(";").strip())
    d = re.sub(r"^\w+(\.ki)?: ", "", " ".join(doc)) or "SPEC.md of Ki as a string (spec-text), for the agent."
    # the panel of the door (door.html) as a string, and the sections the programs on top bring (pages/*.js of each)
    if m == "door":
        page = lambda name, doc, t: "(publish (defn " + name + " :doc \"" + doc + "\" :in () :out (s (& static str)) :eff () :body \"" + t.replace("\\", "\\\\").replace("\"", "\\\"") + "\"))\n"
        js = "".join("// " + p + "\n" + open(os.path.join(d, "pages", p)).read() for d, a in apps for p in a.get("pages", []))
        text = page("door-page", "The panel: a page for the browser of the owner.", open("lib/world/door.html").read()) + page("app-pages", "The sections of the panel that the programs on top of kios bring (JavaScript).", js) + text
    if m == "tl": text = "(publish (defn tl-table :doc \"The table telegram.tl.\" :in () :out (s (& static str)) :eff () :body \"" + open("lib/telegram/telegram.tl").read() + "\"))\n" + text
    if m == "jour":
        for _, a in apps:
            if "utc" in a: text = re.sub(r"(defn tz-offset .*:body )\d+\)", lambda x: x[1] + str(a["utc"] * 60 % 2**64) + ")", text)
    texts[m], docs[m] = text, d[0].upper() + d[1:]
# the forms of a text: (name, the words of the form outside strings and comments)
def forms(text):
    out, i, n = [], 0, len(text)
    while i < n:
        c = text[i]
        if c == ";":
            i = text.find("\n", i); i = n if i < 0 else i
        elif c == "(":
            d, j, words, w, st = 0, i, [], "", 0
            while j < n:
                c = text[j]
                if st == 1:
                    if c == "\\": j += 1
                    elif c == "\"": st = 0
                elif st == 2:
                    if c == "\n": st = 0
                elif c == "\"": st = 1
                elif c == ";": st = 2
                if st == 0 and c not in " \n\t\r()\";":
                    w += c
                else:
                    if w: words.append(w); w = ""
                    if st == 0 and c == "(": d += 1
                    elif st == 0 and c == ")":
                        d -= 1
                        if d == 0: break
                j += 1
            if w: words.append(w)
            k = 1 if words[:1] == ["publish"] else 0
            if len(words) > k + 1 and words[k] in ("defn", "extern", "deftype"):
                out.append((words[k + 1], words[k + 2:]))
            i = j + 1
        else:
            i += 1
    return out
# world-deps: a line for each definition of the library, its module, then the definitions of the library it names;
# a line module-NAME NAME, then the modules it uses
fs = {m: forms(texts[m]) for m in mods}
where = {}
for m in mods:
    for name, _ in fs[m]: where.setdefault(name, m)
lines, muses = [], {m: [] for m in mods}
for m in mods:
    for name, words in fs[m]:
        if name.startswith("module-"): continue
        seen = []
        for w in words:
            # a definition names only those before it: of its module, or of one before
            if w in where and w != name and w not in seen and mods.index(where[w]) <= mods.index(m): seen.append(w)
        lines.append(" ".join([name, m] + seen))
        for w in seen:
            if where[w] != m and where[w] not in muses[m]: muses[m].append(where[w])
for m in mods:
    lines.append(" ".join(["module-" + m, m] + sorted(muses[m], key=mods.index)))
deps = "\n".join(lines) + "\n"
out = open("out/lib.ki", "w")
for m in mods:
    out.write("(publish (defn module-%s :doc \"%s\" :in () :out (n u64) :eff () :body 0))\n" % (m, docs[m].replace("\\", "\\\\").replace("\"", "\\\"")))
    if m == "util":
        out.write("(publish (defn world-deps :doc \"What each definition of the library names of it: a line for each, its name, its module, then the definitions it names; a line module-NAME NAME, then the modules it uses (build.sh).\" :in () :out (s (& static str)) :eff () :body \"%s\"))\n" % deps.replace("\\", "\\\\").replace("\"", "\\\"").replace("\n", "\\n"))
    out.write(texts[m] + "\n")
out.close()
open("out/app.services", "w").write("".join(s + "\n" for d, a in apps for s in a.get("services", [])))
open("out/app.roots", "w").write(" ".join(os.path.join(d, r) for d, a in apps for r in a.get("roots", [])))
