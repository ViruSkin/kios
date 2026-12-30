# On a machine of its own (x86-64)

`x86/` is kios for a PC with UEFI: one file, `kios.efi`, that the firmware starts from a disk, a stick or the network. No Linux, no emulator. `kernel/x86/over.ki` holds the definitions that take the place of
those of `kernel.ki`; `pc.ki` finds out about the machine, `nic.ki` is the network card (`igb.ki`, `rtl.ki`, or `usbnet.ki` on USB), `usb.ki` a disk on USB, `dhcp.ki` asks for an address.

What it needs: x86-64 with UEFI, a network card with a cable (or a telephone, below), and to keep anything a disk at SATA (AHCI) or on USB. It was built for a Supermicro X11SSL-F and runs there, and on a laptop from a stick.

| | works on a real machine | tried in qemu | written, not tried |
|---|---|---|---|
| network | Intel I210; Realtek RTL8168H | Intel 82576 (`igb`), Realtek RTL8139C+ | Intel I211, I350; Realtek RTL8111/8168 and RTL8125 (their rings are those of the 8139C+, the rest is not in qemu) |
| network on USB | a telephone that shares its network (Android) | what speaks RNDIS, ECM or NCM: many adapters | |
| Wi-Fi | Qualcomm QCA6174 | | |
| disk | SATA; a stick on USB (xHCI) | USB 3 | |

For Wi-Fi there is one card, Qualcomm QCA6174 ([below](#wi-fi)). There is no driver for NVMe.

**The keyboard** of a laptop, or one at PS/2, types into the shell on the screen: `ki> ` takes forms there as at a serial port, `(poweroff)` too. The keys are those of a US keyboard, with Shift, Ctrl (Ctrl-C ends a form) and Caps Lock; there is no other
alphabet, and no going back into the line but with Backspace. Who sits at it is the owner, as at a serial port. A keyboard on USB has no driver: such a machine is entered over the network.

All its processors run programs, but the first, which is the kernel's (up to 4093: those that the tables of the firmware name).

```sh
sh build.sh && sh x86/build.sh                   # out/x86/kios.efi; MODEL=NAME.gguf puts a language model in
python3 tools/try.py --x86 FILE                  # try it in qemu, with UEFI: FILE has a line SECONDS|FORM for each form to type
sudo sh x86/pxe.sh MAC                           # start it on a machine of the local network, over the network
```

**The disk.** kios writes only to a disk, or a partition (GPT), whose first sector begins with the letters `kidisk0`. You put them there, and what was on it is lost:

```sh
printf kidisk0 | sudo dd of=/dev/sdXN bs=512 conv=notrunc
```

It keeps there the snapshot of the world (files, session, services), the journals and files (all behind the first quarter, or the first 8 GiB) and the models (the last quarter of the disk; [model](model.md)). With none it lives in memory only.

## From a stick

```sh
sh x86/live.sh                                   # out/x86/kios-live.img, of SIZE (4G): dd if=out/x86/kios-live.img of=/dev/sdX bs=4M
sudo sh x86/live.sh /dev/sdX                     # or the stick itself, all of it; it asks before it writes
```

A machine that is started from the stick (Secure Boot off) runs kios and keeps its world there: the stick has the partition the firmware starts from and one with `kidisk0`. The disks of the machine
are not written to, and are used only if there is no such stick. Nobody needs to type: the address is on the screen (`net: …`), and the door lets in who has the token in `out/live.token`,
which `live.sh` makes; the stick has only its hash, by the service `(service owner (door-owner "HASH"))`.

```sh
curl -H "Authorization: Bearer $(cat out/live.token)" http://ADDRESS/world -d '{"do":"journals"}'
```

`HOST=` names the machine it has its updates from (below); `(keep)` puts them on the stick. The stick has to be in a port of the machine itself, not of a hub, and to have sectors of 512 bytes.
`(poweroff)` switches the machine off with its whole memory kept, and the next start goes on where it was ([power](power.md)): on a stick of 24 GiB or more there is a partition of 16 GiB for it (`PAUSE=`, as many GiB as the machine has).
Pulled out, the stick is not taken back until the next start: the system goes on in memory, and says that nothing is kept.

## No cable: a telephone

With no card in PCI, or none with a cable, kios takes a network card on USB: a telephone with *USB tethering* on (its Wi-Fi is the way then), or an adapter that speaks a standard protocol. It is looked for once a
second, so it can be put in, or taken out and put in again, while kios runs. It must be at a port of the machine itself, not behind a hub. One controller is at work, for a disk or for a network: with the network on
USB the world is not kept on a stick.

Behind a telephone nobody can call kios, so it calls (`reach.ki`): with `HOST=ADDRESS sh x86/live.sh` it asks `x86/serve.py` on that machine for forms to do. `TOKEN=out/live.token python3 x86/serve.py ADDRESS 8070`
there is then as good as its door: `python3 tools/ki.py http://ADDRESS:8070 out/live.token driver.ki`.

## A driver written while kios runs

An image made with `HW=1` (`HW=1 sh x86/live.sh`, or `x86/pack.sh`) lets the programs of the session be drivers of devices: `hw.ki` has for them the functions the kernel's own drivers
stand on (`pci-find`, `pci-bar`, `pr32`, `pw32` and the rest of `kernel/x86/pc.ki`), under the same names. A definition is changed by sending it again; nothing is built, put on a stick or started anew.

```sh
python3 tools/ki.py ADDRESS out/live.token driver.ki        # each form of the file done there, what kios says of it here; it stops at the first refused
curl -H "Authorization: Bearer $(cat out/live.token)" --data-binary '(pr32 (pci-bar (pci-find 768 0 0) 0))' http://ADDRESS/ki
```

`POST /ki` is for the owner alone, in any image. `(hw-ram)` is the real address of 64 MiB in one piece, below 4 GiB if there is room, so that a device with addresses of 32 bits reaches them too; they stay as they are from one form to the next; `(hw-wc a n)`, before
anything there is touched, makes the memory of a video card at `a` write-combining: 20 times faster to write in qemu. The clock is `(dev-time)`, in 100 ns (`hw-time` is the kernel's). Memory of the system
is not shown (a fault) and what the firmware works with can only be read, but a device told to can write anywhere: such an image is for a machine to experiment on. A card that hangs the bus takes the machine with it: off and on.

A read of a register that is never answered holds the processor it is made on, and nothing can take that processor back. The kernel gives it up 2 s after its time is over: the form ends with
`stopped: it does not come back from a read of a device…`, the shell goes on with the others, and the memory of that program stays taken. If the read ends after all, the processor is there again. The kernel itself
never runs a driver on its own processor while there are others.

Such an image keeps its world on the stick like any other. If the machine did not live a minute after its last start, one of its services may be a driver that hangs it: then only the services of the image
are started, and those the world had are in the file `/services.held`.

### A network card whose driver is a program

A driver of the session can be the network card of the system: it shares 1052672 bytes of `(hw-ram)` with the kernel, two rings of 256 frames, and gives them to it with
`(os-open (arr-of u8 47 100 101 118 47 104 119 0) ADDRESS 1)`; how they lie is told at `card-take` in `kernel/x86/over.ki`. The program asks for the address (DHCP) itself. If it ends, or stands still for a second or two,
the kernel lets the card go, and takes another, or the same again. Beside a card of the kernel's own it is the second one ([below](#the-cable-and-wi-fi)); while another program carries one the answer is -16.

## Wi-Fi

`drivers/qca.ki` is such a driver, for Qualcomm QCA6174 (168c:003e), run by `(service wifi (wifi-serve))`. It enters a network with WPA2 and a password (AES), at the rates of 802.11a, up to 54 Mbit/s; not WPA3,
not a hidden network. When it is sent away, or hears nothing for 30 s, it begins anew.

The chip needs a program by Qualcomm, which is not in this repository: `firmware-6.bin` and `board-2.bin` of `ath10k/QCA6174/hw3.0` in linux-firmware, taken apart into `/fw/wifi/fw`, `otp` and `board`.
The key is worked out of the password by its owner:

```sh
python3 tools/wifi.py ADDRESS out/live.token NETWORK     # into a kios that runs
python3 tools/wifi.py NETWORK                            # into out/wifi.key, for a stick:
HW=1 WIFI=1 sh x86/live.sh                               # it is in the network by itself, with no telephone and no cable
```

Whoever holds the key, or such a stick, can enter the network.

### The cable and Wi-Fi

A card of the kernel's own (in PCI) and one of a program (Wi-Fi) carry the network together, each with the address it got. An answer leaves by the card, and from the address, that was asked. What begins here (a connection, a question for a name) goes by the one *at hand*:
the cable if it has one, else Wi-Fi. `(machine)` says both addresses, that one first. The speeds do not add up.

With a Realtek card, in an image with drivers, the cable may come and go: after 2 s without it Wi-Fi is at hand; when it is back, the card asks for an address while all goes on by Wi-Fi, and is at hand as soon as it has one. A connection keeps its address: one by the cable
stands still while it is out, and goes on if it comes back with the same address before either side gives up (the kernel after a minute or so; a program that serves may have less patience, 10 s if it said nothing else).

In the kernel the other card lies in `nt` 720 to 737 and is put in the place of the one at hand (`net-swap`) for as long as something of it is done; word 51 of a socket is the address it has.

## A new system while the machine runs

```sh
HW=1 WIFI=1 sh x86/live.sh                                                  # makes out/x86/kios-live.efi too: the image made for that machine
python3 tools/update.py ADDRESS out/live.token out/x86/kios-live.efi        # into the one that runs; no stick, no firmware
```

The image, signed with `out/update.pem`, comes in by the door (`POST /next`, the owner's) and is started from memory in the place of the kernel that runs; programs, files and services come back from the disk or
the stick (with neither they are lost). Until `(keep)` it is on trial. If it faults, or 180 s go by, which a kernel that hangs cannot prevent as another processor looks at the time (`x86/boot.py`), all devices are cut off
from memory and the system before it is started again from the bytes it was started from. `tools/update.py` says `(keep)` once the new one answers in the network and its shell does what it is told; only
then does the machine start with it. The one it replaces stays on a stick of `x86/live.sh` as `EFI/BOOT/OLD.EFI`: renamed to `BOOTX64.EFI`, it is started again. An update by the service `update` is on trial
the same way, and a version that was not kept is not taken again.

What this does not save from: a kernel that stands in a read no device answers. Then the button, and the stick has the old one.

## A server that renews itself

```sh
HOST=192.168.1.5 NAMES="192.168.1.20 kios.lan" sh x86/server.sh            # HOST: this machine; NAMES: the address and names of the server, for its certificate
EFI=out/x86/kios-server.efi python3 x86/serve.py 192.168.1.5 8070
```

The image begins with the door (80), HTTPS (443), the services of the programs on top, and `update`, which looks at `http://HOST:8070/kios.up` every 10 s. An image is taken if it is newer
and signed with the key of the one that runs: `out/update.pem`, made at the first build. Keep that file: whoever has it can replace the system, and without it the machine takes no update.
The new system starts in place of the old one without the firmware, in a few seconds, and writes itself to the partition the firmware starts from (`keep`) only after it has looked for updates
itself. A bad one is undone by itself, or by switching the machine off and on.

`python3 tools/keep.py OLD.efi NEW.efi 10G` goes this whole way in qemu and compares the file that was kept. Do so before an update of a machine you cannot walk to.

The console is the serial port and the screen; over the BMC of a server `BMC=… BMC_PASS=… python3 tools/console.py FILE` types forms there. It shows what is typed: no secrets there.
