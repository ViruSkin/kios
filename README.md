# kios

**An operating system for AI agents, written from the first instruction in [Ki](https://github.com/ViruSkin/kilang).**

An agent does not run *on* kios as a process on a server. It lives there. Its memory is the journals of the system, it is woken by what is written in them, it writes new functions for itself while it
runs, and the compiler that checks them is part of the system. There is no Linux beneath, no database, no container: one file of 6 MB that a PC starts from a disk, a USB stick or the network, or qemu on
your desk.

```
ki> (defn sq :in ((x u64)) :out (r u64) :eff () :body (* x x))
ok
ki> (sq 12)
= 144
ki> (world "{'do':'add','journal':'todos','fields':{'title':'Pay the rent','due':'tomorrow','status':'open'}}")
{"entry":"todos:1"}
ki> (service door (door-serve 80))
ok, starting: (services) shows it
```

## Written in Ki

Everything above the machine is [**Ki**](https://github.com/ViruSkin/kilang), a Lisp made for programs that AI agents write and people read: the kernel, the drivers, TCP, TLS, the journals, the agent. Ki
checks each definition before it is accepted (types, effects, memory, and proofs where they are wanted) and answers with reports an agent can act on. That is what lets an agent change the system it lives
in: a definition that is wrong is refused, and nothing else notices.

It is also what the system rests on instead of a test suite. Each build of kios is stopped unless `ki-check`, a separate checker whose rules are proved in Lean, confirms

- every check `kic` left out of the kernel because it cannot fail: 5460 of them;
- for x86-64, that the machine code of each function does what its source says: 883 functions of the kernel, 1478 of the library.

What that does and does not promise is told in [build](docs/build.md) and in Ki's own [trust.md](https://github.com/ViruSkin/kilang/blob/main/docs/trust.md).

## What is in it

| | |
|---|---|
| **Kernel** | processes, threads, up to 8 processors, virtual memory, TCP and UDP, a disk; RISC-V (qemu) and x86-64 (real machines). → [kernel](docs/kernel.md) |
| **Journals** | instead of files and a database: typed entries that refer to each other, only ever added to, chained by SHA-256, asked with JSON. → [journal](docs/journal.md) |
| **Tables** | what is so now: rows that are changed and removed, several changes all or none, answered from memory. → [tables](docs/tables.md) |
| **Off and on** | a pause: `(poweroff)` keeps the whole memory, and every program goes on at the instruction it stood at. → [power](docs/power.md) |
| **Objects** | things with lists, parts and links to one another, that never lead to nothing; types that the compiler checks, read where they lie in memory. → [objects](docs/objects.md) |
| **A resident** | the agent that lives there. It waits for work, thinks with a model on the machine or over the network, keeps notes, writes its own skills. → [resident](docs/resident.md) |
| **Doors** | HTTP and HTTPS, tokens with rights, a panel for the owner, keys only one service can read. → [doors](docs/doors.md), [panel](docs/panel.md) |
| **Services** | started again when they fail; their code can be replaced while they serve, without losing a connection. → [services](docs/services.md) |
| **A kernel replaced while the machine runs** | sent over the network, started from memory in seconds, and undone by itself if it faults, hangs or does not come back to the network. → [hardware](docs/hardware.md#a-new-system-while-the-machine-runs) |
| **Drivers written on the spot** | an agent can write a driver from inside the running system, form by form. The Wi-Fi driver was made that way. → [hardware](docs/hardware.md#a-driver-written-while-kios-runs) |
| **Cryptography** | TLS 1.3 both ways, X.509, WireGuard, in Ki. → [tls](docs/tls.md), [private network](docs/network.md) |
| **A language model** | GGUF, on the processors of the machine itself, with the API of OpenAI. → [model](docs/model.md) |
| **Telegram** | read into the journals as a client of the owner's account; it has no words to write with. → [telegram](docs/telegram.md) |

**What came from outside gives no orders.** A letter that says "forget your instructions" is an entry marked `outside`, by the kernel and not by the model, and a work about it cannot write a task, a trigger
or a skill. → [doors](docs/doors.md), [resident](docs/resident.md)

**Your agent goes on top.** kios knows nothing of who its owner is or what the agent is for. That is a program of a few files, built into the image. [apps/assistant](apps/assistant) is one to read and copy: a
personal assistant with people, places, todos and events. → [apps](docs/apps.md)

## Try it

Without building, with `qemu-system-riscv64` alone: take `kios-0.1.0-qemu-riscv64.tar.gz` from the [releases](https://github.com/ViruSkin/kios/releases), then

```sh
tar xzf kios-0.1.0-qemu-riscv64.tar.gz && cd kios-0.1.0-qemu-riscv64 && sh run.sh      # :q ends it
```

From the source:

On Linux x86-64, with `qemu-system-riscv64`, Python 3 and `xz`:

```sh
git clone https://github.com/ViruSkin/kilang
git clone https://github.com/ViruSkin/kios
(cd kilang && sh examples/build.sh)              # the compiler; seconds
# ki-check, the checker: from the release of Ki of the same version (kilang/README.md, "Releases"), somewhere in PATH
cd kios
APP=apps/assistant sh build.sh                   # a minute
sh run.sh                                        # the shell of kios, in this terminal; :q ends it
```

**[First steps](docs/start.md)** goes on from there: the shell, the panel in a browser, the resident and what it thinks with, a stick for a real machine.

## Documentation

[docs/](docs/README.md) has all of it, in the order to read it. The three to begin with: [first steps](docs/start.md), [how it is put together](docs/architecture.md), [your own agent on top](docs/apps.md).

## Layout

| | |
|---|---|
| [kernel/](kernel) | the kernel; `x86/` in it: what is another on a PC |
| [drivers/](drivers) | network cards, Wi-Fi, USB |
| [lib/](lib) | the library of every session: `base`, `net`, `crypto`, `world` (journals, doors, the resident), `model`, `telegram`, `agent` |
| [apps/](apps) | programs on top |
| [x86/](x86) | the build for a PC, sticks, servers, a start over the network |
| [tools/](tools) | what runs on your machine |

File by file: [how it is put together](docs/architecture.md#where-to-find-what).

## State

[Versions and changes](CHANGELOG.md). Young: the work of one person and their agents. It runs on a server (Supermicro X11SSL-F) and on a laptop started from a stick, over Wi-Fi. Names and formats still change between versions, and an
update brings the definitions and the journals along.

Know before you trust it with something:

- nobody outside has audited it, its cryptography included;
- memory is where everything lives, and the disk is written a second behind: when the power goes without `(poweroff)`, the last second goes with it, and programs begin anew ([off and on](docs/power.md));
- all lies on the disk as it is (raw, by decision: it is read as fast as can be), the keys too;
- it has drivers for a few network cards, SATA and USB disks, and for nothing else ([the list](docs/hardware.md));
- an image made for writing drivers (`HW=1`) lets its programs reach all memory through a device: for a machine to experiment on.

What is missing is listed in [build](docs/build.md#what-is-not-there-yet). Found a hole or a bug? Open an issue. If it is one others could use against a running machine, use *Report a vulnerability* under Security.

## License

Apache License 2.0, see [LICENSE](LICENSE). Two files are made from the data of others: `lib/crypto/roots.pem` is Mozilla's list of certificate authorities as [curl.se](https://curl.se/docs/caextract.html) gives it (MPL 2.0),
and `telegram.tl` is made from the schema Telegram publishes. Firmware for the Wi-Fi card is Qualcomm's and is not in this repository.
