#!/bin/sh
# Build the kernel, kic for riscv64 and the library of the sessions into out/, with the kic of the Ki repository next to this one
# (KILANG, ../kilang by default; sh examples/build-kic.sh there makes target/build/kic).
#   sh build.sh                          kios alone
#   APP="apps/assistant" sh build.sh     with a program on top of it (docs/apps.md; several with blanks between). The file .app may hold what APP is when it is not given
set -e
cd "$(dirname "$0")"
kilang=${KILANG:-../kilang}
kic=${KIC:-$kilang/target/build/kic}
check=${KI_CHECK:-$kilang/proof/.lake/build/bin/ki-check}
[ -x "$check" ] || check=$(command -v ki-check) || { echo "there is no ki-check: take it from a release of Ki, or build it (docs/build.md)"; exit 1; }
[ -x "$kic" ] || { echo "there is no $kic: sh examples/build.sh in the repository of Ki, next to this one (docs/build.md)"; exit 1; }
mkdir -p out
app=${APP-$(cat .app 2>/dev/null || true)}
python3 tools/version.py "$kilang"
"$kic" riscv64-virt out/kernel.ki out/kernel
# every check that kic left out of the kernel is shown again by ki-check, the proved checker of Ki (proof/ there: lake build);
# one it cannot confirm ends the build. It takes half a minute, so what it confirmed last (out/kernel.ok) is not shown again
# (it runs while the rest is built)
(
  "$kic" riscv64-virt out/kernel.ki out/kernel.txt why 2> out/kernel.why
  python3 tools/stops.py out/kernel.txt out/kernel.why
  sum=$(cat out/kernel.txt out/kernel.why "$check" | sha256sum)
  if [ "$sum" != "$(cat out/kernel.ok 2>/dev/null)" ]; then
    "$check" out/kernel.txt out/kernel.why
    echo "$sum" > out/kernel.ok
  fi
) &
checking=$!
"$kic" riscv64 "$kilang/compiler/kic.ki" out/kic &
building=$!
# sys, lib, crypto, util, web, the modules of Ki (lib/ there; sha to https are its TLS), tcp and fetch among them, tlsd, update, live, model, llama, spec-text, agent, wg and net, then the modules of the program on top, are the library of every session, compiled once (kic ... lib):
# in kios kic reads only its heads for each form (kic ... with /lib.kil) and puts its code before that of the form
# spec-text: SPEC.md of Ki as a string, for the agent (its quick reference and its tool spec)
{ printf '(publish (defn spec-text :doc "SPEC.md of Ki." :in () :out (s (& static str)) :eff () :body "'
  sed 's/\\/\\\\/g; s/"/\\"/g' "$kilang/SPEC.md"; printf '"))\n'; } > out/spec.ki
# each module begins with a definition module-NAME, whose :doc is the comment at the top of its file: (modules), (funs "tls"),
# :w and apropos find the modules by them
python3 tools/lib.py "$kilang" $app
"$kic" riscv64 out/lib.ki out/lib.kil lib
[ "$(wc -c < out/lib.kil)" -le 12582912 ] || { echo "the library has outgrown its place (12 MiB from 0xC2400000)"; exit 1; }
# the roots of trust (lib/crypto/roots.pem: Mozilla's, as curl.se gives them) for TLS: "kiroots1", their length (8 bytes, the lowest
# first), then the certificates in DER one after another; qemu puts it at 0xC2380000 and the kernel makes it /etc/roots.der
KILANG_LIB=$kilang/lib python3 -c '
import base64, os, re, struct, sys
d = b"".join(base64.b64decode("".join(b.split())) for b in re.findall(r"-----BEGIN CERTIFICATE-----(.*?)-----END CERTIFICATE-----", "".join(open(p).read() for p in sys.argv[1:]), re.S))
d = b"kiroots1" + struct.pack("<Q", len(d)) + d
# 256 KiB on, at 0xC23C0000 (first-files): what the kic in kios reads beside a program, the files of the systems it writes for and the calls of Linux
g = [("/lib/" + n + ".ki", open(os.environ["KILANG_LIB"] + "/" + n + ".ki", "rb").read()) for n in ("linux-start", "bare-start", "virt-start", "efi-start", "linux")]
h, b = b"kifiles1" + struct.pack("<Q", len(g)), b""
for n, c in g: h += n.encode().ljust(64, b"\0") + struct.pack("<QQ", 4096 + len(b), len(c)); b += c + bytes(-len(c) % 4096)
if len(d) > 262144 or len(b) > 258048: sys.exit("the roots of trust or the files of Ki have outgrown their place")
open("out/roots.bin", "wb").write(d.ljust(262144, b"\0") + h.ljust(4096, b"\0") + b)' lib/crypto/roots.pem $(cat out/app.roots)
wait $building
wait $checking
echo "out/kernel: $(wc -c < out/kernel) bytes, out/kic: $(wc -c < out/kic) bytes, out/lib.kil: $(wc -c < out/lib.kil) bytes, out/roots.bin: $(wc -c < out/roots.bin) bytes"
