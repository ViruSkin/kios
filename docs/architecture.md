# How it is put together

```
            the owner's browser     adapters: mail, sensors, …     a model over the network
                       │                        │                            ▲
                       └────── HTTP, HTTPS ─────┘                            │ TLS 1.3
                                     │                                       │
 ┌───────────────────────────────────┼───────────────────────────────────────┼─────────────┐
 │ programs            door ─────────┤              resident ────────────────┘             │
 │ (processes,         https         │              wakes, thinks, writes                  │
 │ user mode)          your services │                 │        │                          │
 │                                   ▼                 ▼        ▼                          │
 │                              /dev/journal       /journal    /ki: a form of Ki, done     │
 ├───────────────────────────────────┼─────────────────┼────────┼──────────────────────────┤
 │ kernel       the journals: checked, numbered, hashed; the disk a second behind         │
 │              processes · memory · TCP/IP · disk · the shell and the world of definitions │
 ├──────────────────────────────────────────────────────────────────────────────────────────┤
 │ frozen       the kernel's code · kic, the compiler · the library · roots of trust        │
 └──────────────────────────────────────────────────────────────────────────────────────────┘
```

## The ideas

**The world is in memory.** Definitions, files, journals, tables, objects: all of it is there, and what is there is kept: nothing waits for a disk. The disk is a side effect of the machines of today, whose memory forgets
when the power goes: it is written behind, a second later, and brings the world back at a start. A machine without one does all the same things, until it is switched off.
`(poweroff)` takes the whole memory there and the next start puts it back, one to one: a pause, of which only the clock tells ([power](power.md)).

**The compiler is part of the system.** A form typed at the shell, sent to the door or written by the resident takes one way: `kic` checks it against the world, compiles it, and the kernel runs it as a process. A
definition that passes becomes part of the world. There is no interpreter and nothing that skips the check.

**What is frozen and what lives.** The kernel's code, the compiler and the library are locked at start, for the kernel itself too, until the machine starts a new system. Everything else can be changed while
it runs: a definition, the code of a service, the panel, the resident's skills. The frozen part is changed by starting another in its place, which takes seconds and is undone if it is no good.

**Rights are the kernel's.** Who wrote an entry, which service reads a key, what came from outside: the kernel or the door knows it from the token or the process, and no text can claim it.

**Fewer promises, kept.** No users, no directories, no terminal for programs, no POSIX. The calls are those Linux has, numbered alike, so that what `kic` makes for Linux runs here: `kic` itself does.

## The way of a request

*"Remind me on Friday to call Ann"*, written in the panel:

1. The browser sends `add` to the journal `inbox` by `POST /world`. The door (`door.ki`) finds the hash of the token in the journal `adapters`, sees that this is the owner, and passes it on with that name.
2. `world-do` (`jour.ki`) makes a record of it. The kernel checks its fields, gives it a number, a time and the hash of the one before, and writes it to the disk. The browser has its answer.
3. The resident (`resident.ki`) sleeps in a `wait` of the journal, and wakes. It puts together what it is told: its persona, the journals there are, its notes, the talk so far, the answers to `look`.
4. It asks the model over TLS. The model answers with requests: `{"do":"add","journal":"todos",…}`. The resident does them, as far as this work may go, and gives back what came of each.
5. The words for the owner go to `outbox`, with the entries that were written. The panel, which waits as well, shows them.

Cut the power at any point: what was answered is there, and what was begun and not ended is begun again.

## Two machines, one kernel

`kernel.ki` is written for the machine `virt` of qemu (RISC-V). For x86-64 `x86/overlay.py` puts it together with the drivers and with `kernel/x86/over.ki`, whose definitions take the place of those of the same name. Processes, the network
above the card, the journals and the shell are the same text on both.

## Where to find what

```
kernel/            the kernel
  x86/             what of it is another on a PC
drivers/           network cards, Wi-Fi, USB
lib/               the library, compiled into every session
  base/  net/  crypto/  world/  model/  telegram/  agent/
apps/assistant/    an example of a program on top
build.sh  run.sh   the build for RISC-V, and its start in qemu
x86/               the build for a PC, and how it gets there: a stick, a server, the network
tools/             what runs on your machine: forms from afar, updates, a run in qemu
docs/
```

| File | |
|---|---|
| **kernel/** | |
| `kernel.ki` | all of it, in sections: memory, files, network, the disk, the journal's part, processes, harts, system calls, the shell, services |
| `x86/over.ki` | what is another on a PC: the start, SATA, models on the disk, the place for a new system |
| `x86/pc.ki` | what the firmware tells, ACPI, PCI |
| **drivers/** | for x86-64; those of qemu's RISC-V machine are in `kernel.ki` |
| `nic.ki` | the network card, whichever it is |
| `igb.ki` `rtl.ki` `usbnet.ki` | cards of Intel, of Realtek, on USB |
| `dhcp.ki` | an address for it |
| `usb.ki` | the USB controller and disks on it |
| `nvme.ki` | a disk at NVMe (an SSD in an M.2 slot), for the kernel and for programs at the same time |
| `qca.ki` | Wi-Fi: a program, not part of the kernel (the module `wifi` of the library) |
| **lib/base/** | |
| `sys.ki` `lib.ki` `util.ki` | the system calls; the helpers; the utilities of the shell |
| `live.ki` `update.ki` `hw.ki` | code replaced while it serves; a new system; drivers as programs |
| **lib/net/** | |
| `tcp.ki` `fetch.ki` `gzip.ki` | connections and names; the web as a client; unpacking |
| `web.ki` | a server of HTTP |
| `wg.ki` `net.ki` | WireGuard; the private network made with it |
| `reach.ki` | calling out when nobody can call in |
| **lib/crypto/** | |
| `crypto.ki` `tlsd.ki` `roots.pem` | cryptography; TLS as a server; the certificate authorities trusted |
| **lib/world/** | |
| `jour.ki` | the journals and their requests |
| `store.ki` `table.ki` | an ordered map, seen through a window on the memory of the kernel; the tables made of it |
| `object.ki` `kind.ki` | the objects made of it, and their requests; `defkind`, objects as values of a program |
| `world.ki` | the one place where a request is taken: `world-do` |
| `door.ki` `door.html` | who comes in from outside; the panel |
| `resident.ki` | the agent that lives there |
| **lib/model/** | |
| `model.ki` `llama.ki` | the engine for language models; the server on it |
| **lib/telegram/** | |
| `mtproto.ki` `tl.ki` `telegram.tl` `telegram.ki` | the protocol; its data; the table of what can be said; what is read |
| **lib/agent/** | |
| `agent.ki` | the agent of the shell |
| **x86/** | |
| `build.sh` `overlay.py` `boot.py` `pack.sh` | the build; the kernel put together; the start code with a new system on trial and the way back; the image |
| `live.sh` `server.sh` `pxe.sh` `serve.py` | a stick; a server; a start over the network; the machine that has the updates |
| **tools/** | |
| `lib.py` | puts the library together. The order of the modules is there: a module sees those before it |
| `ki.py` `update.py` | forms from afar; a new system |
| `try.py` `keep.py` | a run in qemu; the rehearsal of an update |
| `version.py` `release.sh` | the version into the kernel; the archive of a release |
| `proxy.py` | the way to Claude for a key that is not to enter kios |

The rest of the library (JSON, lists, TLS as a client and more) is Ki's own and comes from its repository. To add a module, put `NAME.ki` into a folder of `lib/` and its name into the list in `tools/lib.py`.

Each function has a `:doc` that says what it promises. A comment at the top of a file says why it is there.
