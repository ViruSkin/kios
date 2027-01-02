# Changes

Versions are `MAJOR.MINOR.PATCH`. While MAJOR is 0, a new MINOR may change names, formats and what a program on top has to say; what it takes to go over is told here under **Going over**. A new PATCH only mends.
What the journals hold is kept by every version. The rules, and how a version is made: [docs/build.md](docs/build.md#versions).

## 0.31.3 (2027-01-02)

- Built with Ki 0.104.0, and it is the language inside: signatures are checked faster (the greeting of TLS). The library has its modules `modn` and `curve`.

## 0.31.2 (2027-01-02)

- `(lib)`, going back to the library of the system, compiles of the session only what calls the functions that had been changed, a second instead of four; all of it, as before, if a function had been new.

## 0.31.1 (2027-01-02)

- The watchdog of the chipset did not count where the firmware had switched off the timer of ACPI, by which it does: a machine that stood still was not started anew, though `(machine)` said that the watchdog was on. That timer goes on again, `(machine)` says `on` only when the count was seen to go on, and the machine starts after two minutes (four, if the firmware leaves it to the chipset).

## 0.31.0 (2027-01-02)

- x86-64, Intel chipsets of the 100 series and their like: a machine that stands still as a whole starts anew by itself. The kernel tells the watchdog of the chipset that it is at work; after three minutes without a word that one starts the machine, and the world goes on from the last copy of the memory. `(machine)` says whether it is on, or that the firmware has it locked.
- The journal `system`: starts and what they came from, what a kernel said when it fell, the network going and coming back. It is written by the kernel and can be read over the network after all went on.

## 0.30.3 (2027-01-02)

- x86-64, a Realtek card: when no frame has come for a while the router is asked, and if the card still hears nothing after half a minute it is begun anew; so it is when its link stays away. Before, a card that had gone deaf stayed so until the machine was started again. `(machine)` says how often that was.
- Built with Ki 0.102.0, and it is the language inside.

## 0.30.2 (2027-01-02)

- The copy of the memory is taken by a start that itself lies elsewhere in memory than the system that made it, if the memory the copy is for is free: 0.30.0 refused it.
- Free memory has no part in the copy: the first one is done sooner, and after a failure of the kernel, when all free memory is made zero anew, nothing has to stand still for it (1.6 s before).

## 0.30.0 (2027-01-02)

- x86-64: after a sudden loss of power the world goes on from the copy of the memory, programs and all, as it was some seconds before, if the journal and the files on the disk were not written to since that copy; else it comes from these, as before.
- A program that writes to the same memory over and over no longer keeps the copy from getting done, nor has it written again and again.

## 0.29.0 (2027-01-02)

- x86-64, with a partition for the pause (`kipause0`): a copy of the whole memory goes to the disk while all goes on, then every 2 seconds what was written to since. `(marks)` says how it stands. The start does not take it yet: that is the next step.

## 0.28.1 (2027-01-02)

- What the kernel writes to is marked by pages of 4 KiB too: nothing has to be read to find it, and the first look holds nothing up.

## 0.28.0 (2027-01-02)

- x86-64: the processor marks the memory that is written to, and `(marks)` says how much that was since it was asked last, and for how long all had to stand to find out. It is the first step to a copy of the memory on the disk while all goes on.

## 0.27.3 (2027-01-02)

- Built with Ki 0.101.0, and it is the language inside. The greeting of TLS goes from message to message now, as Ki has it.

## 0.27.2 (2027-01-02)

- Built with Ki 0.98.0, and it is the language inside.

## 0.27.1 (2027-01-01)

- Built with Ki 0.97.0, and it is the language inside.

## 0.27.0 (2027-01-01)

- A definition given anew, a group (`tx`) and a change of the library compile only the definitions that are concerned: the changed ones and all that call them. Before, all definitions of the session were compiled each time. All of them still are when a type or a macro changes, when one of them is made by `defkind` or `deflive`, the first time after a start from the disk, and when what nobody calls any more has made the world twice as long.

## 0.26.1 (2027-01-01)

- Built with Ki 0.96.0, and it is the language inside: a macro of a module no longer changes a variable of its name in another one.

## 0.26.0 (2027-01-01)

- `(lib DEF ...)` compiles only what changes: these functions and all that call them, put onto the library there is. Some seconds are saved each time; what a macro or a type's `:inv` needs still has all of it compiled. `(lib)` takes the library of the system as it lies there, without compiling it.

## 0.25.2 (2027-01-01)

- Built with Ki 0.95.0, and it is the language inside: a number in `let` and `loop` needs no type written to it where its use tells it, `(loop ((i 0)) ...)`.

## 0.25.1 (2027-01-01)

- The last row of the tables goes when it is removed, and so does the last object: the answer said so, but where the tree of the store needed no new node the removal was not kept (since 0.2.0).

## 0.25.0 (2027-01-01)

- Built with Ki 0.94.0, and it is the language inside: the code for x86-64 is shorter and faster (variables in registers), and what was put into a longer array in the body of a `try` is no longer written over after an error.
- Each form of a session is compiled in half the time once more: what the macros of objects only write is no longer read whole.
- A connection whose answer fails to come is closed at once, where it fails (`https-read`, `https-head`); `tls-close` a second time does nothing.
- Out of memory while the tables or objects are read or written gives back at once what was taken for it.

## 0.24.1 (2027-01-01)

- Each form of a session is compiled in little more than half the time: two variables in the library had the names of functions, and through them `kic` read much of the library whole each time.

## 0.24.0 (2027-01-01)

- Programs that take much memory stop less often: who fills memory from one end to the other is given as many pages ahead as it took in a row before, up to 64. Each form of a session is such a program (`kic` takes some 25 000 pages for the smallest).
- After `(kernel DEF ...)` the machine does not make all its free memory zero again, for which programs waited some seconds.

## 0.23.0 (2027-01-01)

- The texts of the library and of the kernel, with which the system changes itself, have no bound of 9 MiB any more: they are taken from the image, which is in memory anyway.

## 0.22.0 (2027-01-01)

- **A change of the kernel takes seconds, not a minute.** `(kernel DEF ...)` compiles only the functions that changed and those that depend on them; the rest is taken from the last compiling, which comes with the image. What comes out is byte for byte what a full compiling gives.

## 0.21.0 (2027-01-01)

- **The world outlives a kernel that falls.** It is in memory, and stays there: the kernel of the image takes the place of the one that faulted or hung, programs and connections go on. Only the program whose call the kernel did at that moment, or the form it began, ends. Before, the world came back from the disk and every program began anew; so it still is if the world in memory does not look sound, if a disk was being written or read at that moment, or if the kernel falls twice within a minute.
- A kernel of `(kernel DEF ...)` that fails on trial, or is not kept, goes the same way: nothing else ends.

## 0.20.0 (2027-01-01)

- A kernel that hangs is noticed after it was kept too: another processor looks at it once a second, and after a minute without a sign of life it is stopped and started again from memory. Before, the machine was silent until somebody switched it off.
- `(last-failure)` tells more of a fault or a hang: the places on the stack of the kernel that it may have been called from.

## 0.19.0 (2027-01-01)

- A system that is kept, and faults all the same, starts again from memory by itself, without the firmware, and `(last-failure)` tells why. The world comes back as the disk has it, programs begin anew. Before, the machine started anew by its firmware, and nobody knew why. A second fall within a minute still goes that way.

## 0.18.0 (2027-01-01)

- `(last-failure)`: what a system or a kernel on trial said at last, when it failed or was not kept and the one before it runs again. `(machine)` says that there is something to read. Before, it stood on the screen only.

## 0.17.2 (2027-01-01)

- A machine with a Realtek card asks the network for the address it had before an update, a pause or a cable that was out. It took any that was given. The network still decides; after a sudden loss of power, or when a system on trial was not kept, kios does not know what it had.

## 0.17.1 (2027-01-01)

- A machine with a Realtek card that gets no address from the network when it starts goes on asking until it has one. It took 192.168.1.40 after 6 s, and kept it.
- When a system on trial was not kept, the disk and the network card are stopped in order before the one before it starts.

## 0.17.0 (2027-01-01)

- A new kernel makes the old form of what lies in memory into its own (`world-turn`), at `(kernel ...)` and at an update: until now a kernel with another form was refused, and an update to one took the world from the disk, with all programs begun anew. The form itself is the same as before.

## 0.16.1 (2027-01-01)

- `(kernel DEF ...)` switched the machine off, as `(poweroff)` does, instead of putting the new kernel in place: do not use it in 0.16.0. The trial begins before the first byte is changed, so what fails in between leads back too.
- `(copy-to-ssd)` says that the stick is to be taken out: updates go to the SSD from then on, and a machine that starts from the stick starts the version the stick had.

## 0.16.0 (2026-12-31)

- The kernel can be changed while the machine runs (x86-64): `(kernel DEF ...)`. kios compiles its own kernel from its text, `/kernel.ki`, beside the one that runs; then the processors stop for a moment and the new one goes on in its place: devices, connections and programs stay as they are. It is on trial until `(keep)`: after 190 s, or when it fails, the machine starts again with the one before. `(kernel)` gives back the one that came with the system. What was changed is `/kernel.own`, and a machine that starts goes over to it by itself. The checker of the build does not look at a kernel made so.
- `reach` goes over to new code also while nobody answers it.

## 0.15.0 (2026-12-31)

- The library can be changed while the machine runs: `(lib DEF ...)`. Its functions are replaced one by one or together, all of it that calls them included; nothing is stopped, the services go over to the new library by themselves, and what does not compile changes nothing. `(lib)` gives back the one that came with the system. Its text is the file `/lib.ki`, what was changed is `/lib.own`.

## 0.14.2 (2026-12-31)

- A server that gave its port to its new code ends when its last connection does. One of its threads went on waiting at the port for as long as the new program had a free one.

## 0.14.1 (2026-12-31)

- A service that is a driver and listens at a port too is not started a second time beside the one that runs, as 0.14.0 did when its code changed: two programs would have worked at one device. Its new code waits until it asks `(new-code)` or ends, or until `(service NAME EXPR)` is given again.

## 0.14.0 (2026-12-31)

- Services go over to new code without being stopped. When a definition they use changes, or the system does, the new code is compiled while the program runs. A server hands over its port when the new program listens, and finishes the connections it has; any other service goes on until it asks `(new-code)` or ends. What does not compile stops nothing.
- After an update the services go over to the library of the new system by themselves; before, they stayed on the old one without a word.
- `(services)` says when new code is being compiled, waits or does not compile, and how many programs of older code still finish their work.
- **Going over**: a service of your own that is a loop is no longer ended when a definition changes. Let it ask `(new-code)`, or give `(service NAME EXPR)` again.

## 0.13.0 (2026-12-31)

- A table may have a field of the type `file`, as a journal: the file lies on the disk as it is, the row says where, how long it is and its SHA-256. `GET /file/stock:milk/image` and `(file-out "stock:milk" "image" "/a.jpg")` give it back; `%XX` in the name of a row is understood.
- A file is found by its hash alone: `"where":{"image":"SHA256"}`, in tables and journals.
- The disk knows where files lie before it knows a row that names one, so nothing is written over them after a loss of power. An entry or a row that names a place where no file lies is refused.

## 0.12.0 (2026-12-31)

- Built with Ki 0.85.0, and it is the language inside: `slice2` gives two parts of one array at the same time, without a copy; `(oom)` is a value; `par-raise` (module `par`) raises an error out of a branch of `par`.

## 0.11.0 (2026-12-31)

- Built with Ki 0.84.0, and it is the language inside: `dot` multiplies by weights of Q4_K, Q5_K, Q6_K and of one bit (Q1_0) as they lie in a GGUF file (x86-64); a field of a struct can be sliced and split.
- The module `mat` of Ki is in the library: `f32-axpby`, matrices of `f64`.

## 0.10.0 (2026-12-31)

- After an update the definitions of a session could stay on the library of the system before, without a word (a field named `io` in a `struct` was enough). They are compiled as they are first, with `fs` for `io` only if that fails; if they do not compile at all, `(machine)` says so, and the next start tries again.
- The network and the store on the SSD copy eight bytes at a time, not one.
- The journal may grow as far as the disk it is on: after `(copy-to-ssd)`, or on a larger disk, its tables go to the new end by themselves. Not if files are kept in it (`/dev/file`): then it stays as it was.

## 0.9.6 (2026-12-31)

- `(ssd-wget "https://example.com/a.bin" "a.bin")`: a file from the web straight into the store on the SSD, as large as there is room for; memory holds a MiB of it. A lost connection is taken up again where it was, and the same command goes on with what came only in part.
- `(ssd-list)`, `(ssd-rm ...)`, the service of the store and `ssd-wget` may run at the same time.

## 0.9.5 (2026-12-31)

- On a disk at NVMe the whole part of kios is for the copy of the world: none of it is set aside for models. Big files have a part of their own there (`kistore1`).

## 0.9.4 (2026-12-31)

- `(copy-to-ssd)`: from now on the copy of the world is on the disk at NVMe, not on the stick: written there from memory while all goes on, without a restart.

## 0.9.3 (2026-12-31)

- A disk at NVMe (an SSD in an M.2 slot): the kernel can keep the world on it, and programs have queues of it for themselves at the same time (`HW=1`). It comes after USB and SATA: who starts from a stick keeps their world there.
- A store for big files on such a disk, read at the speed of the disk: `(ssd-list)`, `ssd-at`, `ssd-get`, `(service store (ssd-serve 8090))`, `tools/store.py`.

## 0.9.2 (2026-12-31)

- `(tx DEF DEF ...)`: a group of definitions is taken at once or not at all, on a system that runs. Functions and what calls them may change their parameters or effects together; no more copies under new names.

## 0.9.1 (2026-12-31)

- Built with Ki 0.80.0, and it is the language inside: `dot` multiplies by weights of Q2_K as they lie in a GGUF file (x86-64), AES-GCM goes by the instructions of the processor (HTTPS), bytes are copied eight at a time, a region has no effect
  (`heap` in `:eff` where there is no `box` is said to be needless; it is no error).
- `(wifi-off)` and `(wifi-on)`.

## 0.9.0 (2026-12-31)

- **A driver may give its device any memory of its program**, as much as the machine has, no longer only the 64 MiB of `(hw-ram)`: `(hw-pages list f at)` tells where each page of the array `f` really lies, `(hw-edge f)` where its first page begins.
  See [docs/hardware.md](docs/hardware.md).
- `(hw-wc a n)` takes all the memory of a video card in one call, not 16 GiB at most.
- **Limits taken away.** The files kept on a disk have a quarter of it, however large it is, not 8 GiB at most (a disk begun by an older kios stays as it is). An answer of unknown length has as much room as the program has addresses, not 4 GiB (`much`). The
  tables and the objects have twice what they need, not 1 TiB. A name of a journal, a table, a kind or a field may have 65 000 letters, not 60.
- **As many network cards as there are drivers for**, not two: one of the kernel's own, and any number driven by programs, all at the same time, each with its address.

## 0.8.0 (2026-12-30)

- **An update is a pause.** The new system takes the world over in memory, as it stands: every program goes on at the instruction it stood at, with its memory, threads, files and connections; programs that drive a device do not notice. In a trial in qemu this
  took 1 to 3 seconds, and a download went on through it. Before, programs began anew from the files and journals. See [docs/power.md](docs/power.md#an-update).
- What was compiled in the session is compiled again for the new library, with the services running on.
- A new system whose world has another form (`world-form` in the kernel) cannot take it over: then an update is as before, and says so.
- **The start of a system could fail**, rarely, on a machine with more than one processor: while the kernel closed its memory, another processor could find its own code not to be run. An update went back to the system before then. Every version had this.

**Going over:** the update *to* 0.8.0 is still as before: programs begin anew. The next one is the first that is a pause.

## 0.7.0 (2026-12-30)

- **The cable and Wi-Fi at the same time.** The machine answers at both addresses, each connection by the card it came by. What begins on the machine goes by the cable. When the cable is out, new connections go by Wi-Fi after 2 s, and those by
  Wi-Fi do not notice; when it is in again, the cable carries the new ones and nobody waits for it. No restart is needed. A connection by the cable goes on if the cable comes back in time. See [docs/hardware.md](docs/hardware.md#the-cable-and-wi-fi).
- **A transfer does not hang any more** when a run of acknowledgements is lost: kios sent again what the other side had long had, and did not believe the answer that said so. Every version had this.
- An RTL8168H stood still, both ways, when the kernel was slow to take what came: with Wi-Fi on, the cable sent 80 Mbit/s with pauses in place of 316. What comes is taken into memory at once now, no more is given to a card than it has room for, and a card that stands still is begun anew within two seconds.
- `(machine)` says both addresses, the one that carries what begins here first. `frames lost for want of room` is new there.

**Going over:** an update as always. Who reads the line `address:` of `(machine)` finds two there, with a comma between them, if there are two.

## 0.6.4 (2026-12-30)

- **Realtek RTL8168H works on a real machine**, 1 Gbit/s. It takes all speeds also where the system before had left it at 10 Mbit/s, and goes on after its cable was out (it received nothing any more until a restart).
- In an image for drivers, 5 s without a cable give the network to Wi-Fi, with another address; where there is no network, a cable that is put in is taken at once.
- The screen moves up by half when it is full. Before, it went on at the top, over what was there.

**Going over:** an update as always.

## 0.6.3 (2026-12-30)

- **The keyboard of a laptop** (or one at PS/2) types into the shell on the screen, so `(poweroff)` can be typed at the machine itself. See [docs/hardware.md](docs/hardware.md).

**Going over:** an update as always.

## 0.6.2 (2026-12-30)

- Built with Ki 0.65.0, and it is the language inside. A program can have some 65 000 threads at the same time (3000 before), as far as addresses go. `defind`: definitions by rules, for proofs.
- `obj-no` (`kind.ki`) is a function, no macro any more.

**Going over:** an update as always. To build it needs Ki 0.65.0: the names of its library declare fewer effects.

## 0.6.1 (2026-12-30)

- **All the memory of a PC is for programs and journals.** Before, all but a quarter was kept for a language model, on a machine with less than 6 GiB to spare even that quarter: of 8 GiB programs had 0.5, now they have 5. A model takes its memory
  when it comes and gives it back when it goes; if programs have taken it, `(model-get)` and `(model)` say so.
- The journals have an eighth of the memory if that is less than 16 GiB, a quarter as before if it is more.

**Going over:** an update as always. The memory `(poweroff)` left on the disk under 0.6.0 is not taken by another version: update a machine that runs.

## 0.6.0 (2026-12-30)

- **`(poweroff)`: a pause.** All that the memory holds goes to the disk as it is, then the power goes off (ACPI). At the next start all of it is put back to where it was and goes on: each program at the instruction it stood at, with its memory
  and its open files; tables, journals, the shell, the services. Only the clock tells. See [docs/power.md](docs/power.md).
- **`(restart)`** without a new system is the same with a start at once, if the disk has room; before, programs began anew.
- The journal `power` says from when to when the machine was off.
- `x86/live.sh` makes a third partition on a stick of 24 GiB or more, `kios-pause`, of 16 GiB (`PAUSE=`), for the memory. A disk without one has the copy in what its journals leave free.
- A driver sees in `(info 401)` how often the machine was off: its device is to be started anew then. The Wi-Fi driver does.

A disk or stick of 0.5.0 is taken as it is. After an update (`tools/update.py`) programs begin anew, as before.

## 0.5.0 (2026-12-30)

- **Ki 0.64.0** (before: 0.59.2). The language knows no operating system any more; the calls of kios are functions of its library (`lib/base/sys.ki`), with the names they had.
- **`kic` in kios** finds what it reads beside a program: `/lib/linux-start.ki`, `bare-start`, `virt-start`, `efi-start` and `linux.ki`. A program with `(import linux)` is compiled and run in kios as on Linux.
- `clock_nanosleep` is answered. `fstat` and `clock_gettime` give the length and the time as their result if the place for the answer is 0.

**Going over**: a program that prints or asks the clock has the effect `fs` now, not `io`. Your definitions are given it by the first start of this version, by themselves; a program on top adds `fs` where its `:eff` has `io` alone, and
drops every `(extern os-...)`. The build wants `kic`, `ki-check` and `lib/` of Ki, all of one version.

## 0.4.0 (2026-12-30)

- **Objects**: things with a number for good, lists, parts and links to one another. A link never leads to nothing, who refers to an object can be asked, several changes are made all or none, a kind gets more fields while it is in use. Beside journals and tables, and apart from both. See [docs/objects.md](docs/objects.md).
- **`defkind`**: a kind of objects as a type of Ki, with functions of its own; a link to the wrong kind does not compile.
- **Tables and objects are read where they lie in memory**: a program has a window on all files of a store, up to 1 TiB, and nothing is copied. The limit of 3 GB for a move of the tables is gone.
- The shell finds names that `defkind` and `deflive` make, also in an expression.

**Going over**: tables of 0.2 and 0.3 are made anew at the first request, which takes longer the more they hold; what the older version had stays beside it until the store is tidied, so an update that is undone finds its tables as they were at the update. After that an older version reads them no more.

## 0.3.0 (2026-12-30)

- **Memory first.** What is written is kept in memory and answered at once; the disk is written a second behind, and nobody waits for it: journals, tables, files, definitions. An entry takes 2 ms (13 before), a change of a row 3 (9 before).
- **A disk that fails** stops nothing: the console says so, all goes on in memory, it is tried again every 10 s (before, the journals took nothing more).
- **Without a disk** files (`POST /file`, the type `file`) work too, in memory.

**Going over**: when the power goes, the last second is lost now, also what was answered. `:save` waits until the disk has all. A start by an older version may say that the journal is broken if the power went in the middle of a write by this one; this one reads it.

## 0.2.0 (2026-12-30)

- **Tables**: rows that are changed and removed, for what is so now (settings, counters, sessions); a journal stays the place for what happened. On the disk before the answer comes, several changes all or none, indexes, counting without loss, waiting for a change. See [docs/tables.md](docs/tables.md).
- **Files of programs** go to the disk by themselves a minute after they were written (before: only with the next change of the world), and at once if opened with `O_SYNC`. Of a file that only grows, only what was added is written.
- Numbers in requests are read up to 10^17 (`after`, `records` and others were cut at 9 digits).

**Going over**: nothing to do. `jour.ki` ends before `world-do` now, which is in the module `world`; a program calls it as before.

## 0.1.2 (2026-12-30)

Written in Ki 0.59.2, which it needs to be built.

- **Processors**: as many as the machine has, up to 4093 on x86-64 and 4095 on RISC-V (8 before). A kernel that was started by an older one, by an update, has 8 at most until the machine is started again.
- **Threads**: some 3000 in one program at the same time, and the first thread has 16 TiB of addresses for its arrays (128 GiB in an image with drivers). A thread starts faster: none of the others is stopped for it.
- A recursion without an end stops at the end of its stack, also where the machine has more memory than that.
- `(look (+ 4096 h))` is processor h (`(+ 128 h)` before).

## 0.1.1 (2026-12-29)

**No numbers to run into.** What the kernel had a fixed number of is bound by the memory of the machine only:

- **Files**: as many and as long as the memory holds (64 before; with the table full the shell stayed silent until a restart), names of 255 bytes. A snapshot writes only what changed, and never over the last one.
- **Forms** are done side by side, each as long as it takes, their text and what they say of any length; none holds the shell or another. Ctrl-C ends the one the shell waits for. The session and the services have no size and no number.
- **Processes, threads, open files, pieces of memory and connections**: tables that grow. No limit of time or memory for a program unless `:limit` says one (0: none); the last 64 MiB are kept, so that a full machine still answers.
- **Connections**: windows up to 64 MiB (window scaling), a congestion window, lost segments sent again at once.
- **Servers** (`http-serve`, the door, live code) make a thread more for each connection that waits when all are busy, instead of 503 after 5 s.
- What is not acknowledged in the network is sent again after 0.3 s, then after twice as long each time (up to 9.6 s), for over a minute; before it was each 0.3 s and given up after 2.7 s, which broke connections over a slow Wi-Fi.
- **The journal**: what is written at once may be as long as a 128th of the memory (1 MiB before). `agenda` for any days, `limit` as large as you like, answers up to 4 GiB. The agent has no number of turns, the resident none of requests, the network a million machines (1024 before), an update any length.
- **Journals**: as many as the disk holds (2047 before), with up to 32 000 fields each (231 before).
- **Requests**: `total` with `by` tells every value there is (the first 340 before, and said nothing of the others), `where` takes any number of conditions (12 before), `entry` shows as many of the entries that refer to it as `limit` says (50 if nothing is said). What the resident reads may be longer than 64 KiB.

**Nothing asks the clock whether something came.**

- What waits is woken by what it waits for, and only that. Before, everything that waited was tried again each 10 ms.
- `(files-after seen ms)` waits for files (`/dev/after`): live code, a model, the keys and the settings of the network are seen as soon as they are there (0.25 to 10 s before).
- When the model does not answer, the resident asks again after 5 to 30 s (30 s to 10 minutes before).

Also:

- **What is it at?** `python3 tools/ki.py ADDRESS TOKEN now` tells the processors and the forms being done, `stop` ends those forms. The kernel answers, not the shell (`POST /sys`, `{"do":"now"}`, `{"do":"stop"}`).
- `(ls)`, the list of `/www/` and the search for a model see all files, not the first 8 KiB of the list.
- Programs have 127 TiB of addresses, not 17: room for some hundred threads with 128 GiB for their arrays each, and for tens of thousands with 1 GiB.
- Mended: a program whose slice of time ended just while the kernel looked at its processor was ended as if a device did not answer.
- Mended: on RISC-V a service that was just made could begin only when a key was pressed.
- Mended: a program that writes much without a pause could pass for a processor that was lost, and be given up.
- Mended: when every processor that could run drivers was lost to a device that does not answer, the next driver waited for ever, and programs behind it with it. It is ended now, and the rest goes on.
- Mended: a program could go on for a moment on the kernel's own processor after it became a driver; a device that did not answer then stopped the whole machine.

**Going over:** worlds and journals of 0.1.0 are read as they are. The other way, 0.1.0 does not read a world with more than 64 files or long names, nor a journal with a record longer than 1 MiB, a field beyond the 231st, or more than 2047 journals. Who relied on a program being stopped after 30 s or at 256 MiB says so: `:limit 30 256`.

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
