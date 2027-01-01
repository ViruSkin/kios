# The kernel and its shell

`kernel.ki` is a kernel for the machine `virt` of qemu (RISC-V 64), compiled by `kic` with no operating system
under it (`kic riscv64-virt`). It runs programs as processes in user mode, each in memory of its own (a page table
of Sv48, pages given as they are touched and freed when the process ends), and takes their system calls as Linux
numbers them (`openat`, `read`, `write`, `close`, `exit`, `exit_group`, and for threads `clone`, `futex`, `mmap`
of memory of no file or of a file, `munmap`). So a program `kic` makes for Linux
runs here as it is — `kic` itself too. Files live in memory.

A program reaches the network through files: `/net/tcp/A.B.C.D/PORT` opened (`os-open`) is a connection of TCP to
that address; `os-read` and `os-write` on it wait (the process sleeps, the others run) until bytes come or there is
room for them; closing it, or the end of the process, closes the connection. Beneath: a driver of virtio-net
(virtio-mmio), ARP, IPv4, ICMP echo, TCP (the handshake, windows, bytes sent again after 0.3 s, FIN,
RST) — all in Ki, in `kernel.ki`. `/net/udp/A.B.C.D/PORT` is a socket of UDP bound to that address: a write sends a
datagram, a read takes the one that came (it waits a second at most after a write, then fails with EAGAIN).
`/net/listen/PORT`, as long as it is open, lets others connect to that port; `/net/accept/PORT` opened is the next
connection that came there (the process sleeps until there is one). A connection is given only when it has said
something, so one that stays silent does not hold a server that serves them in turn; it is closed after 30 s, and a
read or write on one that came gives up (EAGAIN) after 10 s with nothing done. `/net/waited/PORT` is the next one that nobody took, when all who
wait at the port are busy: so a server knows that it needs more threads.

**There is no number of connections, processes, threads or files that the kernel stops at.** Each of them is a record in memory, in tables that grow as they are needed and lie in
frames like everything else: a machine takes as many as its memory holds. The room for what is on its way in a connection grows with it, from nothing to 64 MiB each way (as much as the
free memory allows), and the window is told to the other side in full (window scaling). What waits longest for its bytes is sent again after 0.3 s, then less and less often.

**Nothing asks the clock whether something came.** What waits (a read, `/net/accept`, `/dev/journal`, a futex, `/ki`) sleeps until the thing it waits for happens; the kernel wakes those it concerns, and
sleeps itself until the next time something is due. As a net below, a call that waits is looked at once a second. `/dev/after` is for files: `(files-after seen ms)` in `lib.ki` waits until any file was
written and closed, made or removed. On a PC the kernel looks at the serial port each millisecond, as that keeps 16 bytes only.
`lib.ki` asks DNS over it: `(resolve "example.com")` asks qemu's server (10.0.2.3, which asks this machine's), and
`(dial-host "example.com" 80)` connects by name.

`/dev/random` gives random bytes, from a virtio-rng device (qemu takes them from this machine), also through the
system call `getrandom`; `(random-u64)` and `(random-fill b)` in `lib.ki`. `/dev/time` gives the time of the real-time
clock (8 bytes: nanoseconds since 1970), also through `clock_gettime` (and `os-clock`, from the processor's counter);
`(unix-time)` in `lib.ki`.

As many processes run at once as there are: the timer takes the processor from one every 10 ms and gives it to the next (their
registers, those of floating point too, are kept meanwhile). The shell is not a process: the kernel reads what is
typed between the slices.

`(par a b)` of Ki works in a program: `kic` makes its worker threads with `clone` (sharing the memory of their
process, a copy of its table of files), wakes and waits for them with `futex`, and gives each the memory `mmap`
finds from 4 GiB up (pages given as they are touched, freed by `munmap` or when the process ends). There is no number of threads they
end at, each taking turns with the processes; if there is no memory for one more, a `par` runs its two branches one after the other.
The first thread has 16 TiB of addresses for its arrays (128 GiB in an image with drivers, `HW=1`: there the window on the devices lies in that place). Another asks for 256 GiB in one piece, half of it for arrays, and for less when the 127 TiB
of a program get full: some 3000 threads at the same time. Under each stack 1 MiB is no memory (`mprotect`), so that a recursion without an end stops there. Pieces up to 2 GiB lie below the stack while there is room, larger ones from 1 TiB on. Addresses cost no memory: only pages that are touched do.
A thread's frames count against its process's limit (`:limit`); `exit` ends a thread, `exit_group` (and a fault or
an abort in any thread) the program; `split` gives the two branches the two parts of one array.

Several processors (harts): `run.sh` starts qemu with 4 (`KIOS_HARTS=…`). Hart 0 is the
kernel's: the shell, the network, the disk, the system calls and the faults of pages of every process. The others
only run processes and threads: hart 0 gives one a slot that may run and runs nowhere else (`hw-start` of `kic`) with
its slice of 10 ms on that hart's timer; when it stops (a system call, a fault, the timer), the hart wakes hart 0,
which takes what stopped it as on one hart and gives it back or another. So the two branches of a `par` run at the
same time: four branches of `burn` (10^8 multiplications each) take 2.0 s with 4 harts, 4.7 s with one.
A program ended (by `exit_group`, a fault or `:kill`) first has its threads on other harts stopped (their timer made
due at once). With one hart kios runs them on hart 0 itself, as before.

The shell on the serial port keeps a session of definitions:

```
ki> (defn sq :in ((x u64)) :out (r u64) :eff () :body (* x x))
ok
ki> (sq 12)
= 144
ki> (- (sq 2) 5)
aborted at line 1 (an overflow, an index out of bounds, a division by zero or a cast out of range)
ki> (device d (u u64 0) (mmio-load u))
fault: cause 13 at 0x40012c, address 0x0
ki> (defn spin :in ((n u64)) :out (r u64) :eff (div) :body (loop ((i (the u64 0))) (if (>= i n) i (recur (+ i 1)))))
ok
ki> (spin 18446744073709551615) &
[6]
ki> :ps
[6] running, process 0
free frames: 180215
ki> :kill 6
[6] killed
```

- A definition (`defn`, `deftype`, `extern`, `defmacro`, `defspec`, `deflemma`, or `(publish …)`) is compiled
  once, into the world (below); if nothing is said against it, it is kept.
- An expression of type `u64` becomes the body of `main`; `kic` (a process) compiles it alone against the world
  into a program in a file, and the program is run (a process); its result is printed. What it writes goes to the
  terminal (`os-put`, `os-exit` and the other calls are functions of the library, `lib/base/sys.ki`, over `os-call` of Ki).
- An expression ended by `&` is a job in the background: the shell says its number `[N]` and is ready at once; the
  value is said as `[N] = …` when it comes.
- A fault or an abort of a program ends that program only, and the shell goes on.
- A program may have as much of the processor and of the memory as there is. `:limit S M` sets a limit (S seconds of the processor, M MiB of memory; 0: none), for forms sent to `/ki` too, and
  over it a program is stopped (`stopped: it had 30 s of the processor, the limit (:limit)`); `:limit` shows it. The last 64 MiB of the machine no program gets: a full machine still answers, and can be told what to end.
- Forms are done side by side, as many as are asked for, each as long as it takes, and what they say is kept whole. Ctrl-C ends the one the shell waits for.
- `:net` shows the network (MAC, address, frames, connections), `:ping` pings the gateway (10.0.2.2).
- `:ps` shows the jobs (checking, compiling, running) and the free frames, `:kill N` ends job N, `:s` prints the
  session, `:w` its table, `:forget NAME` takes a definition out, `:save` writes a snapshot to the disk, `:q` ends
  (after a snapshot).

### The world

The definitions of the session are a table of the world, compiled once and kept in memory. `/lib.kil` (frozen, see
below) is its base. A new definition is compiled alone onto the world — `kic riscv64 /jN.ki /jN.kil lib with
/world.kil`, a library on a library: the code, the table of the functions and the heads of the world, then those of
the definition — and if `kic` accepts it, that library is the world: `/world.kil`, which the kernel keeps and no
program may write. A definition of a name the session has takes the place of the old one, and it and all that
calls it is compiled onto the world (all of the session onto `/lib.kil` if a type or a macro changes: `world-part`), so what uses it is checked and compiled anew; if anything is said against it, the
world stays as it was. `:forget NAME` makes it again without that definition, which is refused while something uses
it; the kernel then says what does (`sq is used by: quad`). A definition of a name of the library is the session's alone: what the library itself calls by that name stays.

`(tx DEF DEF ...)` takes a group of definitions together or not at all: those of a name the session has take the places of the old ones, the others are new, and the session is compiled
once, with all of them in it. So a function may change its parameters or its effects together with everything that calls it. If anything is said against it, nothing has changed. In a group
there are definitions only, each name once.

`(lib DEF DEF ...)` changes the library itself, while everything runs: the definitions take the places of those of the same names in its text (`/lib.ki`), new ones are added, and `kic` compiles
them, and all in the library that calls them, onto the library there is, beside it (`lib-part`; all of the library if a macro, an expansion, a spec or the `:inv` of a type needs one of them, or if that is more than half of it), then what of the session is concerned (`world-part`; all of it in the same cases). Only when both are accepted is it the library, and what in it calls a changed function calls the new one. Until then, and if
anything is said against it, nothing has changed. The services go over to it by themselves ([services](services.md#new-code-and-nothing-stops)). `(lib)` alone gives back the library that came with the
system, which is there compiled. What was changed is in `/lib.own`, and is there again after a loss of power; a system with another library (an update) begins with its own, and `(machine)` says that the changes are not in it:
they belong into its sources by then.

`(kernel DEF DEF ...)` does the same to the kernel, on x86-64: its text is `/kernel.ki`. Only the functions that changed are compiled, and those that depend on what changed in them: the rest is taken from what `kic` kept of the last compiling (its word `again`; `/j0.kernel`, which comes with the image and lives in memory only), byte for byte what a full one gives. When it is compiled (some seconds; all goes on meanwhile) the processors stop, the numbers of the kernel are put aside, the new code lies where the old one did and takes the numbers up again (`kern-go`, `kern-took?`; `hw-call` 13 of `x86/boot.py`).
No device is begun anew and no memory moves. It is on trial for 190 s: `(keep)` makes it the kernel from then on, else the kernel that came with the system takes its place, and the world goes on in memory ([hardware](hardware.md)). `(kernel)` alone: the one that came with the system.
The changes add up in `/kernel.own`; a machine that starts begins with the kernel of its image and goes over to the changed one at once (`kern-back`), if they were made to that very kernel. A change of how the world lies in memory is made so too: the new kernel says which forms it can take over (`world-form`) and makes the old one into its own when it takes the numbers up ([an update](power.md#an-update)). There is no way back to a kernel that does not know the new form but the disk, so such a change belongs into the next image soon: `(poweroff)` under it is a start from the disk, not a pause, until then. A change of `x86/boot.py` takes an update.
Two things the build does are not done here: `ki-check` does not compare the code with the text, and no one looks for a check left where it could stop the machine. What is changed so belongs into the repository before the next image.

```
ki> (defn sq :in ((x u64)) :out (r u64) :eff () :body (* x x))
ok
ki> (defn quad :in ((x u64)) :out (r u64) :eff () :body (sq (sq x)))
ok
ki> (quad 3)
= 81
ki> (defn sq :in ((x u64)) :out (r u64) :eff () :body (+ x x))
ok
ki> (quad 3)
= 12
ki> :forget sq
(rejected … :msg "unknown name sq" …)
sq is used by: quad
ki> :w
library: sys 7, lib 39, crypto 46, pki 57, tls 29, https 22, util 51, web 27, spec 1, agent 22, …; (modules), (funs "tls")
defn sq
defn quad
2 definitions; /world.kil: 461552 bytes
```

A definition takes about 0.6 s, an expression 0.3 to 0.4 s, however long the session is. The source of each definition
is kept beside its code (`:s`).

### A window on a family of files

Files named `NAME-1`, `NAME-2`, … of 64 MiB at most can be seen as one row of bytes: open the first with `O_DIRECTORY` (`os-open` with 65536) and map it (`map-file`), up to 64 TiB. File N lies at (N − 1) · 64 MiB. A
program sees the pages of the files where they are in the memory of the kernel, to read only; one it writes to becomes its own, and nobody else sees that. Where there is no file all is 0. What is added to the
files later is seen in pages that were not looked at before. While a program has such a window none of its files can be removed or cut (`EBUSY`). The tables and the objects are read this way.

### The snapshot on the disk

The world is kept on a disk (virtio-blk, `disk.img`, made by `run.sh`): there is no file system on it, only the
last snapshot of the world — the session's sources (`/session.ki`), its code (`/world.kil`) and the files programs
made (named blobs), not those of the system or of the jobs. A snapshot is written a second after
a change of the world or a write to a file opened with `O_SYNC` ([tables](tables.md)), a minute after a program closed any other file it had written, and at once by `:save`, by `:q` and before the machine starts again for an update.
But for these three nobody waits for it. If the disk fails, the console says so, all goes on in memory, and it is tried again every 10 s. Two places on the disk take turns, and sector 0, written last, says which
holds the last one, so a snapshot cut short leaves the one before. At start the kernel takes it back:

```
disk: 256 MiB, snapshot 12 taken back: 1873 bytes of session
ki> (quad 3)
= 81
```

If `/lib.kil` is not the one the world was compiled on (a new system), the session's sources are compiled again
on it at start (`compiled again on this library`): the definitions stay, their code follows the system. A list of effects that has `io` and not `fs`, as kios before 0.5
wanted it, is given `fs` (`eff-wide`).

## Programs that run programs

`(run "/bin/kic riscv64 /a.ki /a")` runs a program, prints what it says and gives its exit code; `:run /a` does it from the shell.
`(low)` makes a program and its threads give way: they run when no other wants the processor (`llama-serve` does so, and the door
answers while the model thinks). `(guard STEPS BYTES e)` of Ki stops a computation that takes too long or too much, as an error the
program can catch.

## The frozen part

First thing at start the kernel locks memory with the PMP of RISC-V (`hw-pmp`), with entries that hold for the
kernel itself and stay until the machine is reset: its own code (0x80000000 – 0x80200000) can be read and run but
not written, and 0xC2000000 – 0xC3000000, where qemu put `kic`, the library of the sessions and the roots of trust,
can only be read. These three are the system's files `/bin/kic`, `/lib.kil` and `/etc/roots.der`: not copied, read
where they lie; opening one to write or truncate it fails (`EROFS`, -30). A slip of the kernel, or anything a
program asks of it, cannot change them; only a new system (a new start) does. The rest — the files a session makes,
the definitions of the session — is live and can change. This is the first step to the image of a world in memory:
a frozen core (kernel, compiler, base library), and around it functions that are made, changed and let go.

On x86-64 there is no PMP; the same is done by the tables of pages (`hw-call` 8 of `boot.s`), whichever address the memory is
written through: the kernel's code, the loader under it and their tables are read and run only, no other memory runs in ring 0
(nor does the memory of programs: SMEP, SMAP), 0xC2000000 – 0xC3000000 is only read. No call takes it back; a new
system that starts in the place of this one makes tables of its own. It is weaker than the PMP in one thing: the kernel makes the
tables of its programs, and a wrong entry in one could still show a program a locked page to write. The model is not locked there:
another may take its place (`(model "NAME")`).

## Memory (physical)

| | |
|---|---|
| 0x80000000 | the code of the kernel: frozen, read and run only |
| 0x80200000 | the kernel's arrays, values, boxes (as `kic` lays out a program with no OS) |
| 0xC2000000 | `kic`, put there by qemu: frozen, read only (to 0xC3000000) |
| 0xC2400000 | the library of the sessions and its text (`out/lib.bin`: `/lib.kil`, `/lib.ki`), put there by qemu: frozen |
| 0xC2380000 | the roots of trust (`out/roots.bin`), put there by qemu: frozen |
| 0xC23C0000 | the files of Ki that `kic` reads beside a program (`/lib/linux-start.ki` and others; the second half of `out/roots.bin`): frozen |
| 0xC3000000 | the rings and buffers of virtio-net |
| 0xC3030000 | the ring and buffer of virtio-rng |
| 0xC3040000 | the ring of virtio-blk, the head of a request; from 0xC3050000 the directory of a snapshot (100 KiB); from 0xC3080000 the memory of the driver of NVMe (64 KiB) |
| 0xC3100000 | bytes going to and from the disk (1 MiB) |
| 0xC3FFF000 | the length and the name of the model, if there is one (`run.sh`) |
| 0xC4000000 – 0xF0000000 | frames for the processes (page tables and pages), taken from a list of the free ones |
| 0xF0000000 | the mailboxes of the harts from 1 on (4 KiB each, their stacks at the top), as `kic`'s start-up has them |
| below 0xFF000000 | the stack of the kernel |
| 0x100000000 | the model, put there by qemu (`KIOS_MODEL`): frozen, read only |

A process sees its program where Linux would put it (the code at 0x400000, that of a form of a session at 0x50000000; its memory from 0x7ff000 to 0x42000000) and its stack
below 0x3FFFFFF000; what is larger than 2 GiB from `mmap` is seen from 0x10000000000 (1 TiB) to 0x7F0000000000 (127 TiB). The code can be read and run, nothing else can be run, and the code is never written: not by the program, nor by a system call for it, and `mmap` and
`munmap` do not take it. The code of a file that may change (all but the frozen ones) is taken into memory when the program starts. So what runs is what kic wrote.
