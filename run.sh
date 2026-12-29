#!/bin/sh
# Start kios in qemu (after sh build.sh): the shell is on this terminal; :q ends it (or Ctrl-A X).
# The network is qemu's own (user): kios is 10.0.2.15, this machine 10.0.2.2 (python3 tools/proxy.py: Claude, see lib.ki).
# Port 80 of kios (a service: web.ki) is http://127.0.0.1:8088 on this machine (KIOS_WEB names another port), port 443 (https-serve) https://127.0.0.1:8443 (KIOS_HTTPS).
# The world is kept on a disk (virtio-blk): disk.img, made at the first start (KIOS_DISK names another).
# 4 harts (KIOS_HARTS): hart 0 is the kernel's, the others run the programs.
# KIOS_MODEL=NAME.gguf: a language model (llama.ki): the file is put into the memory of the machine above 4 GiB (which is that
# much larger), and before it a page that says how long it is and its name (at 0xC3FFF000; empty with no model). Port 8080 of kios
# (service llama (llama-serve 8080 2048)) is then http://127.0.0.1:8089 on this machine (KIOS_LLAMA names another port).
model=${KIOS_MODEL:+$(realpath "$KIOS_MODEL")}
cd "$(dirname "$0")"
mem=2048
if [ -n "$model" ]; then
  [ -f "$model" ] || { echo "no such file: $model"; exit 1; }
  size=$(stat -Lc %s "$model")
  mem=$((2048 + (size + 67108863) / 67108864 * 64))
  python3 -c 'import os, struct, sys; n = os.path.basename(sys.argv[1]).encode(); n = n if len(n) < 55 else n[:50] + b".gguf"[-5:]; sys.stdout.buffer.write(b"kimodel1" + struct.pack("<Q", int(sys.argv[2])) + n + b"\0")' "$model" "$size" > out/model.head
  set -- -device "loader,file=$model,addr=0x100000000,force-raw=on" -device loader,file=out/model.head,addr=0xC3FFF000,force-raw=on "$@"
fi
disk=${KIOS_DISK:-disk.img}
[ -f "$disk" ] || truncate -s 256M "$disk"
exec qemu-system-riscv64 -M virt -bios none -m ${mem}M -smp ${KIOS_HARTS:-4} -nographic -kernel out/kernel \
  -device loader,file=out/kic,addr=0xC2000000,force-raw=on -device loader,file=out/lib.kil,addr=0xC2400000,force-raw=on -device loader,file=out/roots.bin,addr=0xC2380000,force-raw=on \
  -global virtio-mmio.force-legacy=false -netdev user,id=n0,hostfwd=tcp:127.0.0.1:${KIOS_WEB:-8088}-:80,hostfwd=tcp:127.0.0.1:${KIOS_HTTPS:-8443}-:443${model:+,hostfwd=tcp:127.0.0.1:${KIOS_LLAMA:-8089}-:8080} -device virtio-net-device,netdev=n0 -device virtio-rng-device \
  -drive file="$disk",if=none,format=raw,id=d0 -device virtio-blk-device,drive=d0 "$@"
