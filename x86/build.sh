#!/bin/sh
# kios for x86-64 with no operating system: out/x86/kios.efi, a UEFI application (from a disk, a stick, the network). After sh ../build.sh
# (its out/kernel.ki, out/lib.ki and out/roots.bin). MODEL=NAME.gguf puts a language model in too.
#   sh x86/build.sh
set -e
cd "$(dirname "$0")/.."
kilang=${KILANG:-../kilang}
kic=$(realpath "${KIC:-$kilang/target/build/kic}")
check=${KI_CHECK:-$kilang/proof/.lake/build/bin/ki-check}
[ -x "$check" ] || check=$(command -v ki-check) || { echo "there is no ki-check: take it from a release of Ki, or build it (docs/build.md)"; exit 1; }
check=$(realpath "$check")
mkdir -p out/x86
# the kernel: pc.ki, the drivers, dhcp.ki, then kernel.ki with the definitions of over.ki in place of its own
python3 x86/overlay.py out/kernel.ki kernel/x86/over.ki kernel/x86/pc.ki drivers/igb.ki drivers/rtl.ki drivers/usb.ki drivers/nvme.ki drivers/usbnet.ki drivers/nic.ki drivers/dhcp.ki > out/x86/kernel.ki
"$kic" x86_64 "$kilang/compiler/kic.ki" out/x86/kic & a=$!
"$kic" x86_64 out/lib.ki out/x86/lib.kil lib & b=$!
# all of it, and what kic keeps of it (kernel.kept) for the system, which then compiles only what (kernel DEF ...) changes
rm -f out/x86/kernel.kept; "$kic" x86_64-efi out/x86/kernel.ki out/x86/kernel again
# the machine code of the kernel and of the library is compared with their source by ki-check, function by function (docs/trust.md of the Ki
# repository): one that is not confirmed ends the build. What was confirmed last (out/x86/code.ok) is not looked at again
(
  code() { "$kic" $1 $2 out/x86/$3.elf names; "$kic" $1 $2 out/x86/$3.txt why 2> out/x86/$3.why; r=0; "$check" code out/x86/$3.elf out/x86/$3.txt out/x86/$3.why > out/x86/$3.said || r=$?; cat out/x86/$3.said
    # 2: some it does not read. That may be only code that takes in other code while it runs (live.ki: the effect dyn)
    [ $r = 0 ] || { [ $r = 2 ] && ! grep -v '^machine code confirmed' out/x86/$3.said | grep -v ': the effect dyn$'; }; }
  sum=$(cat out/x86/kernel.ki out/lib.ki "$kic" "$check" | sha256sum)
  if [ "$sum" != "$(cat out/x86/code.ok 2>/dev/null)" ]; then
    { cat out/lib.ki; echo; echo '(publish (defn main :in () :out (r u64) :eff () :body 0))'; } > out/x86/lib-main.ki
    code x86_64-efi out/x86/kernel.ki kernel-code & k=$!
    code x86_64 out/x86/lib-main.ki lib-code
    wait $k
    echo "$sum" > out/x86/code.ok
  fi
) & c=$!
wait $a; wait $b; wait $c
# kept by another kic than the system has, it would not be read there
cmp -s "$kic" out/x86/kic || { rm -f out/x86/kernel.kept; out/x86/kic x86_64-efi out/x86/kernel.ki out/x86/kernel again; }
python3 tools/libbin.py out/x86/lib.kil out/lib.ki out/x86/lib.bin out/x86/kernel.ki out/x86/kernel.kept
KIC=$kic sh x86/pack.sh
ls -l out/x86/kios.efi | cut -d' ' -f5-
