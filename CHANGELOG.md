# Changes

Versions are `MAJOR.MINOR.PATCH`. While MAJOR is 0, a new MINOR may change names, formats and what a program on top has to say; what it takes to go over is told here under **Going over**. A new PATCH only mends.
What the journals hold is kept by every version. The rules, and how a version is made: [docs/build.md](docs/build.md#versions).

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
