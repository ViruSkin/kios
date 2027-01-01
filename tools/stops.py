# stops.py TEXT LIST (kic ... why): the functions of the kernel with a check left in them, which could stop the machine.
# Only the shell, the disk and the start may have some (below): not what a program can reach (its traps, system calls,
# its end), nor the scheduler, the harts, the network, the jobs. Another one ends the build.
import re, sys
may = set("""blk-init blk-io lib-mark disk-put-file disk-get-file snapshot restore main first-files
put-str put-arr feed head-word skip-blank sym-stop word-at form-end def-name same-bytes sess-find put-sub job-file lib-is
say-mods say-world uses-word say-users ends-amp forget-start forget-name digits-end digits-of serv-file serv-name serv-start
serv-list serv-do command group-has group-put group-new group-read group-src start-group
jour-read jour-batch jour-more? jour-init
pz-io pz-put pz-get pz-part pz-frames pz-world pause-mid pause-room pause-ask pause-do pause-back pause-head world-nums sess-again
lib-mark0 lib-of lib-start lib-next lib-done lib-name lib-no lib-part part-kind form-slot word-next world-part lib-sess
own-of kern-mark kern-why kern-go kern-took? kern-gone kern-start kern-next kern-keep kern-back sum-now nums-put""".split())
text = open(sys.argv[1], "rb").read()
left, fn = {}, None
for line in open(sys.argv[2]):
    f = line.split()
    if len(f) != 5: continue
    if f[0] == "F":
        i = text.rfind(b"(defn ", 0, int(f[1]) + 8)
        fn = text[i + 6:i + 80].split()[0].decode()
    elif f[2] == "0" and f[4] == "0":      # in the copy that trusts :pre, and not shown needless
        left[fn] = left.get(fn, 0) + 1
bad = {k: v for k, v in left.items() if k not in may}
if bad or not text or fn is None:
    sys.exit("a check that could stop the kernel, where there may be none: " + str(bad))
print(f"checks left in the kernel: {sum(left.values())}, all in {len(left)} functions of the shell, the disk and the start")
