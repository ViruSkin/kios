# Changes

Versions are `MAJOR.MINOR.PATCH`. While MAJOR is 0, a new MINOR may change names, formats and what a program on top has to say; what it takes to go over is told here under **Going over**. A new PATCH only mends.
What the journals hold is kept by every version. The rules, and how a version is made: [docs/build.md](docs/build.md#versions).

## Unreleased

- Mended: **1024 files instead of 64.** With the table full the shell could neither take a form nor give its answer, and stayed silent (`503 the shell does not answer`) until the machine was started again. **Going over:** worlds of 0.1.0 are read as they are; one with more than 64 files is not read by 0.1.0.
- `(ls)`, the list of `/www/` and the search for a model see all files, not the first 8 KiB of the list.
- **No form holds the shell for ever.** One given to `/ki` or `POST /ki` that is not done after 9 minutes (or 4 times the processor time of `:limit`, if that is more) is ended, and the next has its turn.
- **What is it at?** `python3 tools/ki.py ADDRESS TOKEN now` tells the processors and the forms being done, `stop` ends those forms. The kernel answers, not the shell (`POST /sys`, `{"do":"now"}`, `{"do":"stop"}`).
- Mended: when every processor that could run drivers was lost to a device that does not answer, the next driver waited for ever, and programs behind it with it. It is ended now, and the rest goes on.
- Mended: a program could go on for a moment on the kernel's own processor after it became a driver; a device that did not answer then stopped the whole machine.

## 0.1.0 (2026-12-29)

The first version with a number.

- **The kernel**: processes, threads, up to 8 processors, virtual memory, TCP and UDP, on RISC-V (qemu) and x86-64 (real machines, UEFI).
- **The world**: definitions checked and compiled as they are typed, kept in a snapshot; journals that are only added to, chained by SHA-256.
- **The resident**, its triggers, tasks, notes and skills; the doors with tokens; the panel; sections and programs on top.
- **Services**, started again when they fail, whose code can be replaced while they serve.
- **A new kernel while the machine runs** (x86-64): on trial until it is kept, undone by itself if it faults, hangs or does not come back to the network.
- **Drivers as programs** (`HW=1`), among them Wi-Fi for Qualcomm QCA6174. A program stuck in a register of a device is given up, and the system goes on.
- **TLS 1.3** both ways, WireGuard, Telegram (only read), language models in GGUF on the machine's processors.
- **A version**: said at the start, by `(machine)` and in the panel.

Built with Ki 0.57.0.
