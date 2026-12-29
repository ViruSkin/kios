#!/bin/sh
# The image for a machine of its own: the door at port 80 and by TLS at 443 (NAMES: the address and names of its certificate), the services of the programs on top of kios
# (out/app.services), and update, by which it renews itself from x86/serve.py on this machine (HOST:8070; docs/update.md)
#   HOST=192.168.1.5 NAMES="192.168.1.20 kios.lan" sh x86/server.sh          then EFI=out/x86/kios-server.efi python3 x86/serve.py $HOST
# OUT=…: another file, for a rehearsal (tools/keep.py): what lies at the place that is served goes to the machine at once
SERVICES="(service door (door-serve 80))
(service https (https-serve 443 80 \"${NAMES:?}\"))
$(cat "$(dirname "$0")/../out/app.services")
(service update :every 10 (update \"http://${HOST:?}:8070/kios.up\"))" OUT=${OUT:-out/x86/kios-server.efi} sh "$(dirname "$0")/pack.sh"
