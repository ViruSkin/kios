"""out/lib.ki: the library of every session, of the modules of kios, those of Ki and those of the programs on top (APP: directories with an app.json, docs/apps.md).
  python3 tools/lib.py KILANG [APP ...]        build.sh runs it. It writes too: out/app.services (what the image starts with), out/app.roots (more roots of trust)"""
import glob, json, os, re, sys
apps = [(d, json.load(open(os.path.join(d, "app.json")))) for d in sys.argv[2:]]
mods = "sys lib crypto util web float buf bytes fmt map vec json text list strs dict nums mat par own-list kept sha base file ed25519 x25519 aead pk tcp hw cert tls http https fetch reach tlsd update live model spec agent jour store table object kind world door ssd llama resident wg net gzip tl mtproto telegram wifi".split()
path_of = {os.path.basename(p)[:-3]: p for p in glob.glob("lib/*/*.ki")}; path_of.update(wifi="drivers/qca.ki", spec="out/spec.ki")      # where each lies: the order is that of mods
for d, a in apps:
    for m in a.get("modules", []):
        if m in mods: sys.exit("two modules are named " + m)
        mods.append(m); path_of[m] = os.path.join(d, m + ".ki")
ki = "float buf bytes fmt map vec json text list strs dict nums mat par own-list kept sha base file ed25519 x25519 aead pk cert tls http https".split()      # modules of Ki itself (lib/ there), as they are but for their imports: what they have of linux.ki is in sys.ki here
# a try whose body takes memory of a region around it ki-check does not read (docs/trust.md of Ki): in tls.ki and https.ki that memory is taken before the try, or the
# connection is closed where the error arises (tls-close a second time does nothing). Each text must be there as often as is said, or the build stops: look whether Ki reads them by now
fixes = {
  "tls": [
    (":body (try (ed25519-seed r) (catch (e file-fail) (raise (tls-fail 1 0))))))",
     """:body (let d (new-arr r 32 (the u8 0))) (try (region g (let s (ed25519-seed g)) (let e (bytes-copy s 0 32 d 0)) ()) (catch (e file-fail) (raise (tls-fail 1 0)))) d))

(publish (defn tls-public-in :doc "x25519-public into d. Raises tls-fail 3." :rgn (d k) :in ((d (&! d (arr u8))) (secret (& k str))) :out (u unit) :eff (div (err oom) (err tls-fail))
  :body (try (region g (let s (x25519-public g secret)) (let e (bytes-copy s 0 32 d 0)) ()) (catch (e x25519-bad) (raise (tls-fail 3 0))))))

(publish (defn tls-shared-in :doc "x25519-shared into d. Raises tls-fail 3." :rgn (d k a) :in ((d (&! d (arr u8))) (secret (& k str)) (theirs (& a str))) :out (u unit) :eff (div (err oom) (err tls-fail))
  :body (try (region g (let s (x25519-shared g secret theirs)) (let e (bytes-copy s 0 32 d 0)) ()) (catch (e x25519-bad) (raise (tls-fail 3 0))))))""", 1),
    ("(let hello (tls-hello g (tls-random g) session (try (x25519-public g secret) (catch (e x25519-bad) (raise (tls-fail 3 0)))) host))",
     "(let public (new-arr g 32 (the u8 0))) (tls-public-in public secret)\n    (let hello (tls-hello g (tls-random g) session public host))", 1),
    ("(try (file-put (deref (. t fd)) (text-done g first)) (catch (e file-fail) (raise (tls-fail 1 0))))",
     "(let begun (text-done g first))\n    (try (file-put (deref (. t fd)) begun) (catch (e file-fail) (raise (tls-fail 1 0))))", 1),
    ("(let shared (try (x25519-shared g secret theirs) (catch (e x25519-bad) (raise (tls-fail 3 0)))))",
     "(let shared (new-arr g 32 (the u8 0))) (tls-shared-in shared secret theirs)", 1),
    ("(try (tls-start r fd host roots) (catch (e tls-fail) (do (net-close fd) (raise e))))",
     "(let t (tls-state r fd 256))\n  (try (tls-greet t host roots) (catch (e tls-fail) (do (net-close fd) (raise e))))\n  t", 1),
    (":body (when (!= (deref (. t stage)) 4) (try (tls-send t 21 (arr-of u8 1 0) 0 2) (catch (e tls-fail) ()))) (net-close (deref (. t fd)))",
     ":body (when (!= (deref (. t fd)) 18446744073709551615) (when (!= (deref (. t stage)) 4) (try (tls-send t 21 (arr-of u8 1 0) 0 2) (catch (e tls-fail) ()))) (net-close (deref (. t fd))) (set! (. t fd) 18446744073709551615))", 1)],
  "https": [
    ("""  (when (and secure (= (len roots) 0)) (raise (https-fail 7 0)))""", """  (when (and secure (= (len roots) 0)) (raise (https-fail 7 0)))
  (let t (if secure (tls-state r 0 256) (tls-plain r 0)))""", 1),
    ("  (try\n    (do\n      (let t (if secure (try (tls-start-by r fd (deref (. u host)) roots until) (catch", "  (set! (. t fd) fd) (set! (. t until) until)\n  (try\n    (do\n      (when secure (try (tls-greet t (deref (. u host)) roots) (catch", 1),
    ("(raise (https-fail 4 (+ (* 100 why) more)))))))) (tls-plain r fd)))\n      (set! (. t until) until)\n", "(raise (https-fail 4 (+ (* 100 why) more)))))))))\n", 1),
    ("(region g (try (text-u64 (text-part g at (+ e 1) (len at))) (catch (e fmt-bad) 0)))", "(region g (let p (text-part g at (+ e 1) (len at))) (try (text-u64 p) (catch (e fmt-bad) 0)))", 1),
    ("    (try (dns-dial-by (if (= (len at) 0) (deref (. u host)) (text-part g at 0 e)) to until)", "    (let h (if (= (len at) 0) (deref (. u host)) (text-part g at 0 e)))\n    (try (dns-dial-by h to until)", 1),
    ("(try (tls-write t (text-done g q)) (catch (e tls-fail) ())))\n      t)", "(let all (text-done g q))\n        (try (tls-write t all) (catch (e tls-fail) ()))))", 1),
    ("    (catch (e oom) (do (net-close fd) (raise e))))))\n", "    (catch (e oom) (do (net-close fd) (raise e))))\n  t))\n", 1),
    ('(let p (try (https-answer-of r t (text-eq method "HEAD")) (catch (e https-fail) (do (tls-close t) (raise e)))))', '(let p (https-answer-of r t (text-eq method "HEAD")))', 1),
    ('(let roots (try (cert-roots g) (catch (e file-fail) "") (catch (e pk-bad) "")))', "(let roots (https-roots g))", 1)]}
def fixed(m, text):
    for a, b, n in fixes.get(m, []):
        if text.count(a) != n: sys.exit(m + ".ki of Ki has changed (fixes in tools/lib.py): " + a[:80])
        text = text.replace(a, b)
    if m == "https":
        # what reads an answer closes the connection when it fails
        i, j = text.index("(publish (defn https-more "), text.index("(publish (defn https-header\n")
        part, n = re.subn(r"\(raise (\(https-fail (?:\d+|\(if [^()]*(?:\([^()]*(?:\([^()]*\)[^()]*)*\)[^()]*)* 8 5\)) 0\))\)", r"(do (tls-close t) (raise \1))", text[i:j])
        if n != part.count("(https-fail ") or n < 10: sys.exit("https.ki of Ki has changed (fixes in tools/lib.py): how reading fails")
        text = text[:i] + """(publish (defn https-roots :doc "cert-roots, \\"\\" if they cannot be read." :rgn (r) :in () :out (d (& r str)) :eff (fs div (alloc r) (err oom))
  :body (region g
    (let all (new-arr g (much) (the u8 0)))
    (let n (try (region h (let s (cert-roots h)) (bytes-copy s 0 (len s) all 0)) (catch (e file-fail) (the u64 0)) (catch (e pk-bad) (the u64 0))))
    (text-part r all 0 n))))

""" + part + text[j:]
    return text
# kic reads whole at each form of a session what a macro names, and all that this names (kl-whole), though an expansion only writes those names and never computes them.
# So in the templates of kind.ki a function that is called is written as a name put together of two parts, and a type, which is no macro, has the names as fields:
# by that kic keeps their heads (kl-trim). A form takes less than half the time so. To go when kic passes over what stands in a template
def templates(text):
    names = set()
    def call(x):
        n = x[1]
        if n.startswith("kd-"): return x[0]      # computed by the expansion itself
        names.add(n); a, b = n.split("-", 1)
        return "((unq (join (quote " + a + "-) (quote " + b + ")))" + x[2]
    out, i = "", 0
    while True:
        a = text.find("(quasi ", i)
        if a < 0: break
        d, e, st = 0, a, False
        while True:
            c = text[e]
            if st:
                if c == "\\": e += 1
                elif c == "\"": st = False
            elif c == "\"": st = True
            elif c == "(": d += 1
            elif c == ")":
                d -= 1
                if d == 0: break
            e += 1
        parts = re.split(r'("(?:\\.|[^"\\])*")', text[a:e])
        out += text[i:a] + "".join(y if k % 2 else re.sub(r"\(((?:ob|st|os|put)-[a-z][a-z0-9-]*)([ )])", call, y) for k, y in enumerate(parts)); i = e
    if len(names) < 10: sys.exit("tools/lib.py finds no calls in the templates of kind.ki")
    return "(publish (deftype kind-names :doc \"The functions the macros of this module write (tools/lib.py).\" :body (struct " + " ".join("(" + n + " u64)" for n in sorted(names)) + ")))\n" + out + text[i:]
texts, docs = {}, {}
for m in mods:
    path = sys.argv[1] + "/lib/" + m + ".ki" if m in ki else path_of[m]
    text = open(path).read()
    if m in ki: text = fixed(m, re.sub(r"(?m)^\(import .*\)$", "", text))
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
    if m == "kind": text = templates(text)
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
# what these macros write is hidden (templates), so (lib DEF ...) would not find who uses them: the library itself does not
for m in mods:
    for name, words in forms(texts[m]):
        if m not in ("kind", "spec") and {"see-objects", "change-objects", "defkind"} & set(words): sys.exit(name + " of " + m + " uses a macro of kind.ki: see lib-part of kernel.ki")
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
