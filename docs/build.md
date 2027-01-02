# Build and run

Needs `qemu-system-riscv64`, Python 3 and the [Ki repository](https://github.com/ViruSkin/kilang) next to this one (`../kilang`, or `KILANG=…`), built (`sh examples/build.sh` there; Ki 0.94.0 or later; this version is built with
0.102.0), and `ki-check` of the same version: from the release of Ki in `PATH`, built in `../kilang/proof` (`lake build`), or named by `KI_CHECK=…`.

```sh
sh build.sh       # out/kernel (the kernel), out/kic (kic for Linux riscv64, which the kernel runs), out/lib.kil (the library of the sessions), out/roots.bin
sh run.sh         # the shell on this terminal
```

`build.sh` stops if a check that `kic` left out of the kernel is not shown again by `ki-check`, the checker of the Ki
repository that is proved in Lean (4321 checks, half a minute, only when the kernel has changed).
`x86/build.sh` also stops if the machine code of a function of the kernel for x86-64 or of the library is not shown to do what its source says
(`ki-check code`: 883 and 1476 functions; it is asked only when something has changed. A function that takes in other code while it runs, `live.ki`, may stay unread).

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
jobs. A check could only stop the kernel there. `tools/stops.py` looks at that in each build: the 184 checks that are left are in 34
functions of the shell, the disk and the start, and one anywhere else ends the build.

What `:total` does not say: that the answer is right, that a write to an address (`po8`, `po64`) goes where it should, or that
memory is not used up.

The network is that of qemu (`-netdev user`): kios is 10.0.2.15, the machine qemu runs on is 10.0.2.2:

```
ki> :ping
ping 10.0.2.2: 1026 us
```

## Versions

The file `VERSION` has the number, [CHANGELOG.md](../CHANGELOG.md) what is new in each. The build writes it into the kernel (`tools/version.py`), with that of the Ki it was built with; kios says both in its first
line, in `(machine)` and in the panel under Overview:

```
ki> (machine)
kios: 0.31.2, written in Ki 0.102.0
build: 1798533684
…
```

`build` is another number: the seconds since 1970 when an image for x86-64 was made (`VERSION=…` of `x86/pack.sh` gives another). By it a machine knows whether an update is newer than what it runs, so a
new image of the same version is taken too. `(version)` gives it to programs.

To make a version: the number in `VERSION`, what is new in `CHANGELOG.md`, both builds from a clean copy, a run of each, `sh tools/release.sh`, then the tag `vX.Y.Z` with the archive. An image for a PC is not among the files of a
release: it holds the key its updates are signed with and its owner's token, so everybody builds their own.

## What is not there yet

- Decided, not missing: the world lives in memory, the disk is a side effect of the machines of today, written behind and raw.
- The journals take a quarter of the memory (an eighth on a PC with less than 16 GiB); what is older than fits is read from the disk. `(poweroff)` and `(restart)` bring the memory back as it was ([power](power.md)); so does an update, unless the new system says that its world has another form.
- Programs cannot read the terminal (only files and connections): the system belongs to the agent, not to someone who types.
- The shell prints results of type `u64` only.
- 4093 processors on x86-64, 4095 on RISC-V; some 65 000 threads in a program at the same time (its 47 bits of addresses); 32 000 fields in a journal, names of 65 000 letters (as many as their bits in a record can tell); the network has a million machines; the library has 12 MiB of room (2.6 taken; the build says so if it is more). IPv4 only; of TLS only 1.3, with no
  revocation of certificates.
- RISC-V and x86-64 only (`hw-user` is not there for AArch64).
