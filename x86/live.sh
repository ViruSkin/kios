#!/bin/sh
# kios on a stick: a machine started from it runs kios, touches none of its own disks, and keeps the world on the stick. After sh x86/build.sh.
#   sh x86/live.sh                      out/x86/kios-live.img, of SIZE (4G), to be written to a stick with dd
#   sudo sh x86/live.sh /dev/sdX        the stick itself, all of it: what was on it is lost
# The door (80, and 443 by TLS) lets in who has the token in out/live.token, made here if it is not there; the stick has only its hash. The address is
# on the screen. NAMES: the names in its certificate; HOST: the machine that has its updates and that it calls for work (x86/serve.py); MODEL: a language model (GGUF).
# WIFI=1 (with HW=1): it enters a network over the Wi-Fi card QCA6174 by itself (docs/hardware.md), with the firmware in out/fw/qca6174 and the key in out/wifi.key.
# PAUSE: how many GiB of it are for the memory of the machine, which goes there when the power goes off (docs/power.md): as much as it has. 16 on a stick of 24 GiB or more, else 0
# (then the copy lies in what the journals leave free).
# HW=1: its programs may be drivers of devices (docs/hardware.md); it takes a new system from tools/update.py alone, and keeps the world on the stick.
set -e
cd "$(dirname "$0")/.."
to=$1; efi=out/x86/kios-live.efi
who() { if [ -n "$SUDO_USER" ]; then sudo -u "$SUDO_USER" "$@"; else "$@"; fi; }      # what is made here is not root's
if [ -n "$to" ]; then
  [ -b "$to" ] || { echo "$to is no disk"; exit 1; }
  [ "$(lsblk -dno TYPE,TRAN "$to" | tr -s ' ')" = "disk usb" ] || { echo "$to is no disk on USB"; exit 1; }
  ! lsblk -nro MOUNTPOINTS "$to" | grep -q . || { echo "$to is in use: unmount it first"; exit 1; }
  lsblk -o NAME,SIZE,MODEL,FSTYPE,LABEL "$to"
  printf 'All that is on it will be lost. Type %s to go on: ' "$to"; read -r yes; [ "$yes" = "$to" ] || exit 1
fi
[ -s out/live.token ] || who sh -c 'umask 077; od -An -tx1 -N24 /dev/urandom | tr -d " \n" > out/live.token'
hash=$(tr -d '\n' < out/live.token | sha256sum | cut -c1-64)
renew="
(service update :every 10 (update \"http://$HOST:8070/kios.up\"))"; [ -z "$HW" ] || renew=
if [ -n "$WIFI" ]; then
  for f in out/fw/qca6174/fw out/fw/qca6174/otp out/fw/qca6174/board out/wifi.key; do [ -s $f ] || { echo "there is no $f (docs/hardware.md)"; exit 1; }; done
  FILES="$FILES /fw/wifi/fw=out/fw/qca6174/fw /fw/wifi/otp=out/fw/qca6174/otp /fw/wifi/board=out/fw/qca6174/board /key/wifi/net=out/wifi.key"
fi
who env FILES="$FILES" HW="$HW" MODEL="$MODEL" VERSION="$VERSION" KILANG="$KILANG" OUT=$efi SERVICES="(service owner (door-owner \"$hash\"))
(service door (door-serve 80))
(service https (https-serve 443 80 \"${NAMES:-kios.lan}\"))${HOST:+$renew
(service reach (reach \"$HOST:8070\" \"$hash\"))}${WIFI:+
(service wifi (wifi-serve))}" sh x86/pack.sh
# two partitions, or three (PAUSE): the one the firmware starts from (FAT32: the system, the one before it, OLD.EFI, and room for a new one), and that of kios
mb=$(( $(stat -c %s $efi) / 1048576 * 3 + 64 ))
if [ -z "$to" ]; then to=out/x86/kios-live.img; rm -f $to; truncate -s "${SIZE:-4G}" $to; fi
all=$(( $([ -b "$to" ] && blockdev --getsize64 "$to" || stat -c %s "$to") / 1048576 )); [ -n "$PAUSE" ] || { PAUSE=0; [ $all -lt 24576 ] || PAUSE=16; }
at=$((mb * 2048 + 2048)); third=
if [ "$PAUSE" -gt 0 ]; then
  p=$(( (all - 1 - PAUSE * 1024) * 2048 )); [ $p -gt $((at + 2097152)) ] || { echo "no room for PAUSE=$PAUSE on $all MiB"; exit 1; }
  third="start=$p,type=L,name=kios-pause"; at="$at,size=$((p - at))"
fi
printf 'label: gpt\nstart=2048,size=%s,type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B,name=kios-start\nstart=%s,type=L,name=kios\n%s\n' $((mb * 2048)) "$at" "$third" | sfdisk -q --wipe always --wipe-partitions always "$to"
esp=$(mktemp out/x86/esp.XXXXXX); trap 'rm "$esp"' EXIT
truncate -s ${mb}M "$esp"; mkfs.fat -F 32 -s $(( mb > 512 ? 8 : 1 )) -n KiOS "$esp" > /dev/null 2>&1
export MTOOLS_SKIP_CHECK=1
mmd -i "$esp" ::/EFI ::/EFI/BOOT; mcopy -i "$esp" $efi ::/EFI/BOOT/BOOTX64.EFI; mcopy -i "$esp" $efi ::/EFI/BOOT/OLD.EFI
dd if="$esp" of="$to" bs=1M seek=1 conv=notrunc,sparse status=none
# the mark of kios, and nothing of a world that was there before: of its snapshots (from the first sector on), its models (models-area of kernel/x86/over.ki)
# and its journal (jour-area of kernel.ki)
at=$((mb * 2048 + 2048)); n=$(sfdisk -d "$to" | sed -n 's/.*start= *'$at', size= *\([0-9]*\).*/\1/p')
m=$n; [ $n -lt 2097152 ] || m=$(( (n - n / 4) / 8 * 8 ))
q=$((m / 512 * 128)); h=$((m / 256 * 128))
if [ $q -gt 16777216 ]; then j=16777216; elif [ $q -gt 4194304 ]; then j=$q; elif [ $h -gt 4194304 ]; then j=4194304; else j=$h; fi
for s in 0 $j $m; do [ $((s + 2048)) -gt $n ] || dd if=/dev/zero of="$to" bs=512 seek=$((at + s)) count=2048 conv=notrunc status=none; done
[ -z "$third" ] || printf kipause0 | dd of="$to" bs=512 seek=$p conv=notrunc status=none
printf kidisk0 | dd of="$to" bs=512 seek=$at conv=notrunc status=none
sync "$to"; ls -l "$efi" | cut -d' ' -f5-; echo "$to is ready; the token of the owner: out/live.token"
