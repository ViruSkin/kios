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
 │ kernel       the journals: checked, numbered, hashed, on the disk before the call returns│
 │              processes · memory · TCP/IP · disk · the shell and the world of definitions │
 ├──────────────────────────────────────────────────────────────────────────────────────────┤
 │ frozen       the kernel's code · kic, the compiler · the library · roots of trust        │
 └──────────────────────────────────────────────────────────────────────────────────────────┘
```

## The ideas

**The world is in memory.** Definitions, files, journals: all of it is there, the disk is what brings it back after the power went. The kernel writes a snapshot of the definitions and files after each change of the
world, and each entry of a journal at once.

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

`kernel.ki` is written for the machine `virt` of qemu (RISC-V). For x86-64 `x86/overlay.py` puts it together with the drivers and with `x86/over.ki`, whose definitions take the place of those of the same name. Processes, the network
above the card, the journals and the shell are the same text on both.

## Where to find what

| File | |
|---|---|
| **the kernel** | |
| `kernel.ki` | all of it, in sections: memory, files, network, the disk, the journal's part, processes, harts, system calls, the shell, services |
| `x86/over.ki` | what is another on a PC: the start, SATA, models on the disk, the place for a new system |
| `x86/pc.ki` | what the firmware tells, ACPI, PCI |
| `x86/igb.ki` `rtl.ki` `usbnet.ki` `nic.ki` `dhcp.ki` | network cards: Intel, Realtek, on USB; which one it is; an address |
| `x86/usb.ki` `qca.ki` | the USB controller and disks on it; Wi-Fi, which is a program and not part of the kernel |
| `x86/boot.py` | the start code of Ki with what kios adds: a new system on trial, the way back |
| **the library, in every session** | |
| `sys.ki` `lib.ki` `util.ki` | the system calls; the helpers; the utilities of the shell |
| `tcp.ki` `fetch.ki` `tlsd.ki` `web.ki` | connections, the web as a client, TLS and HTTP as a server |
| `crypto.ki` `wg.ki` `net.ki` | cryptography, WireGuard, the private network |
| `jour.ki` `door.ki` `resident.ki` | the requests of the journals, the doors, the agent |
| `live.ki` `update.ki` `reach.ki` `hw.ki` | code replaced while it serves, a new system, calling out when nobody can call in, drivers as programs |
| `model.ki` `llama.ki` | the engine for language models, the server on it |
| `mtproto.ki` `tl.ki` `telegram.ki` `telegram.tl` | Telegram |
| `agent.ki` | the agent of the shell |
| **the rest** | |
| `door.html` | the panel |
| `apps/assistant/` | an example of a program on top |
| `build.sh` `x86/build.sh` `x86/pack.sh` | the builds, and the image of a machine |
| `x86/live.sh` `x86/server.sh` `x86/pxe.sh` `x86/serve.py` | a stick, a server, a start over the network, the machine that has the updates |
| `tools/` | `ki.py` forms from afar, `update.py` a new system, `try.py` a run in qemu, `keep.py` the rehearsal of an update, `lib.py` puts the library together |

Each function has a `:doc` that says what it promises. A comment at the top of a file says why it is there.
