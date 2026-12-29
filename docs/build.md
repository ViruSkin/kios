# Build and run

Needs `qemu-system-riscv64`, Python 3 and the [Ki repository](https://github.com/ViruSkin/kilang) next to this one (`../kilang`, or `KILANG=…`), built (`sh examples/build.sh` there; Ki 0.55.0 or later; tried with
0.56.0), and `ki-check` of the same version: from the release of Ki in `PATH`, built in `../kilang/proof` (`lake build`), or named by `KI_CHECK=…`.

```sh
sh build.sh       # out/kernel (the kernel), out/kic (kic for Linux riscv64, which the kernel runs), out/lib.kil (the library of the sessions), out/roots.bin
sh run.sh         # the shell on this terminal
```

`build.sh` stops if a check that `kic` left out of the kernel is not shown again by `ki-check`, the checker of the Ki
repository that is proved in Lean (5300 checks, half a minute, only when the kernel has changed).
`x86/build.sh` also stops if the machine code of a function of the kernel for x86-64 or of the library is not shown to do what its source says
(`ki-check code`: 868 and 1475 functions; it is asked only when something has changed. A function that takes in other code while it runs, `live.ki`, may stay unread).

255 functions of `kernel.ki` are marked `:total true`: `kic` has shown that no check is left in them that could stop the
kernel, and that each returns. Among them are the page tables and frames, loading a program, the files, the network from
the frame that came to the socket, and the system calls but `munmap` and those that end a program. They need the lengths of the
kernel's arrays and the bounds of the numbers in its state (the slot at hand, the job in front, the free frames, the harts):
`ok-k` and `ok-n` say them once, as invariants of the type `kst` (`:inv true`). Not marked:

- what waits for something outside: another hart (`stop-group`, and so `munmap`, the end of a program and `on-trap`), the disk,
  `:ping`;
- the loop of the kernel (`sched`, `main`), which is not to return;
- the shell, which reads what is typed, and the snapshot.

What a program can reach has no check left either where it is not marked: its traps and its end, the harts, the scheduler, the
jobs. A check could only stop the kernel there. `tools/stops.py` looks at that in each build: the 219 checks that are left are in 38
functions of the shell, the disk and the start, and one anywhere else ends the build.

What `:total` does not say: that the answer is right, that a write to an address (`po8`, `po64`) goes where it should, or that
memory is not used up.

The network is that of qemu (`-netdev user`): kios is 10.0.2.15, the machine qemu runs on is 10.0.2.2:

```
ki> :ping
ping 10.0.2.2: 1026 us
```

## What is not there yet

- The journals are not encrypted on the disk, and are kept on this machine only. (Decided: the world lives in memory, the disk is a last resort.)
- Programs cannot read the terminal (only files and connections): the system belongs to the agent, not to someone who types.
- The shell prints results of type `u64` only; a file a program writes is on the disk only after the next snapshot (`:save`).
- 1024 connections at once in all, 256 files and connections open in a process (its threads share them), IPv4 only; of TLS only 1.3, with no
  revocation of certificates.
- `/key/` is in the snapshot on the disk as it is, not encrypted.
- RISC-V and x86-64 only (`hw-user` is not there for AArch64).
