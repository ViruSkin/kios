#!/bin/sh
# Start kios on one machine of the local network over the network (UEFI, PXE), beside the router's DHCP: it still gives the addresses,
# this only tells the machine with the address MAC what to start, and serves that (out/x86/kios.efi). Until Ctrl-C; the ports it needs
# are open in ufw only meanwhile.
#   sudo sh x86/pxe.sh MAC [INTERFACE]
mac=$1; if=${2:-$(ip route show default | sed -n 's/.* dev \([^ ]*\).*/\1/p' | head -1)}
[ -n "$mac" ] && [ -n "$if" ] || { echo "usage: sudo sh x86/pxe.sh MAC [INTERFACE]"; exit 1; }
net=$(ip -4 -o addr show dev "$if" | awk '{print $4; exit}' | sed 's/\.[0-9]*\/.*/.0/')
d=$(mktemp -d); chmod 755 "$d"; cp "$(dirname "$0")/../out/x86/kios.efi" "$d/kios.efi"; chmod 644 "$d/kios.efi"
fw() { [ -n "$NOUFW" ] || ufw $1 allow in on "$if" proto udp to any port 67,69,4011 comment kios > /dev/null; }
trap 'fw delete; rm -r "$d"' EXIT; trap : INT TERM
fw ""
echo "waiting for $mac on $if ($net); Ctrl-C ends it"
dnsmasq --keep-in-foreground --conf-file=/dev/null --log-facility=- --log-dhcp --user=${RUNAS:-nobody} --pid-file= --port=0 --interface="$if" --bind-interfaces \
  --dhcp-range="$net,proxy" --dhcp-host="$mac,set:kios" --dhcp-ignore=tag:!kios --enable-tftp --tftp-root="$d" \
  --pxe-service=tag:kios,X86-64_EFI,kios,kios.efi --pxe-service=tag:kios,BC_EFI,kios,kios.efi
