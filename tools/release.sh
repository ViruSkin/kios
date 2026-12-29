#!/bin/sh
# out/release/kios-VERSION-qemu-riscv64.tar.gz: kios for qemu, ready to run, of what sh build.sh made; its SHA-256 beside it.
# An image for a PC is not made for others: it holds the key its updates are signed with and the token of its owner, so everybody builds their own (x86/live.sh).
#   APP=apps/assistant sh build.sh && sh tools/release.sh
set -e
cd "$(dirname "$0")/.."
v=$(cat VERSION); n=kios-$v-qemu-riscv64; d=out/release/$n
grep -q ":body \"$v, written in Ki" out/kernel.ki || { echo "out/ is not of version $v: sh build.sh first"; exit 1; }
rm -rf "$d"; mkdir -p "$d/out"
cp out/kernel out/kic out/lib.kil out/roots.bin "$d/out/"
cp run.sh LICENSE README.md CHANGELOG.md VERSION "$d/"
tar c -C out/release --sort=name --owner=0 --group=0 --numeric-owner "$n" | gzip -n > "out/release/$n.tar.gz"
(cd out/release && sha256sum "$n.tar.gz" | tee "$n.tar.gz.sha256")
