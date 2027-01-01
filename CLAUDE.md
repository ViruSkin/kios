**THE SYSTEM HAS NO LIMITS; only the hardware has limits.** Never write a fixed size, count or length "with room to spare": what there is of memory, disk and devices is the only bound. A limit found is a fault: remove it.

**THE CONSTANT: the world of kios, its processes, files, tables, journals and all else, lives ONLY IN RAM.** The disk or stick is a crutch of today's computers, which lose their RAM without power: a copy of the RAM to bring it back from, never the place where something lives. To the agent inside, power off and on is a pause: all goes on from where it was, and only the clock tells. Judge every design by this first.

# kios: for the agent that works on it

What kios is: [README.md](README.md); how each part works: `docs/` (the map: [docs/architecture.md](docs/architecture.md)). Here: how to work on it, and what not to break.

- **What belongs here.** The system, for anybody's agent. Who an owner is, what they keep, how their agent speaks: a program on top (`docs/apps.md`, `apps/assistant`). No names, addresses, tokens or
  plans of a person in this repository; notes of your own go into `CLAUDE.local.md` (not in git).
- Everything in this repository is in English.
- The world lives in memory; the disk is a last resort. No small limits: there is memory enough.
- The system belongs to the agent: programs do not read the terminal.
- The version is in `VERSION`; what a user of kios would notice goes into `CHANGELOG.md` with the change (docs/build.md, Versions).
- No sets of tests. What holds it together is the build (`ki-check` confirms every check that was left out). Run a new thing once by hand and look at it: `tools/try.py`.

## Build and run

```sh
sh build.sh                     # RISC-V, a minute; kic and ki-check from ../kilang (or KILANG=…; ki-check also from PATH). APP=… or the file .app: programs on top
sh x86/build.sh                 # x86-64; after build.sh if the library has changed
sh run.sh                       # the terminal of kios in qemu
python3 tools/try.py FILE       # type the forms of a file, show what came of them (--x86: on x86-64)
sh x86/live.sh                  # a stick that starts kios and keeps its world (docs/hardware.md)
python3 tools/update.py ADDRESS TOKENFILE IMAGE   # a new system into a kios that runs; a bad one is undone by itself (docs/hardware.md)
python3 tools/keep.py OLD NEW 10G   # an update as on a real machine; before one goes to a machine far away
```

The build stops at anything the checker does not confirm. Only functions with the effect `dyn` (`live.ki`) may stay unread. The library is `lib/*/NAME.ki`; the order of the modules is in `tools/lib.py`: a function stands before what calls it.

## Traps

- The loops of the scheduler run at each waking of a thread: one division too many there took a third of the speed of the model. After a change look at the speed of the model.
- The cells `nt` are shared by `kernel.ki` and `x86/`: before you take one look for its number in both. Free words of the machine: `kword` in `kernel/x86/over.ki`.
- The library lies at 0xC2400000 (`kernel.ki`, `run.sh`, `x86/pack.sh`, which stops if two things of the window meet). On x86-64 its text, that of the kernel and what `kic` kept of it have no place there: they stay in the image and become files at the start (`pack-part`, `part-file`): what is new and large goes the same way. One changed while kios runs (`lib-start`) is in files (nt 760, 761): ask `lib-seen` or those, not the address.
- The type `kst` has no room for a field more: new numbers go into the arrays `hs`, `g` and `nt`. What there may be many of goes into a table that grows (`tab-mk`) or the record of a slot (`pw`), never into an array of fixed length.
- What a macro or a function with the effect `expand` names, and all that these name, `kic` reads whole at each form of a session (`kl-whole`; it goes by words: a variable with the name of a function counts). No variable there may be called as a function of the library is, and little may be named: look at how long `(+ 1 2)` takes.
- `(lib DEF ...)` finds by words which functions call a changed one (`lib-part`, `kernel.ki`): a function of the library that reaches another by a name put together in a macro is not found. So none of the library uses the macros of `kind.ki` (`tools/lib.py` stops at one). The same holds for the definitions of the session (`world-part`): one made by `defkind` or `deflive` has all of them compiled.
- `ki-check` does not read a `try` whose body takes memory of a region around it: take it before the `try`, or begin a region in the body. `tools/lib.py` changes the modules of Ki so (`fixes`), and the templates of `kind.ki` (`templates`): it stops when a text of Ki is another one.
- What waits says until when (`wait-to`), and what happens says so (`woke`, `sock-woke`): a new thing to wait for needs both, or it is seen a second late.
- An array for an answer of unknown length is `(much)` long: zeros cost nothing until they are written.
- `/ki` (the shell for programs) is for processes, not their threads; the door hands such work to its own process (`door-shell`).
- Page tables have four levels on both machines; on x86-64 the 512 GiB from 512 GiB on are the kernel's.
- A disk is asked through `disk-cmd` (`kernel/x86/over.ki`), a network card through `nic.ki` and `kword` 30: SATA or USB, Intel, Realtek or on USB (`usbnet.ki`: kind 4, its frames through `net-next` and `net-go`), a program (kind 5: `card-take`; Wi-Fi is one, `drivers/qca.ki`, in the library as the module `wifi`). Registers above 512 GiB are seen only through `pci-bar` (`kernel/x86/pc.ki`).
- There may be many network cards (`net-swap`, `kernel.ki`; those after the second wait in a table: `net-turn`): `nt` 0, 5 to 7, 13 to 17 and 20 to 27 are of the one at hand only. What answers a frame runs while its card is at hand; what sends by itself for a connection goes through `tcp-seg`, never `tcp-seg1`.
- The ring of a card (256 frames) must never get full of what came: an RTL8168H stands still then. `net-take` empties it before each frame is worked at; what takes long in the kernel looks there too.
- `sh x86/live.sh` only packs: `sh x86/build.sh` before it, or the image holds the kernel of the last build.
- The journal has no limit and lies in pieces in memory: so programs see it through a window (`av` in `jour.ki`), never `get w` for a word of the log.
- The calls of the system are functions over `os-call`: `lib/base/sys.ki` for programs, the first lines of `kernel.ki` and `x86/pc.ki` for the kernel. A new one goes there; no `extern os-…` but the four of the language.
- `(kernel DEF ...)` puts another kernel in place while devices and programs go on (`kern-go`, `kernel/x86/over.ki`): what a kernel knows must lie in `nt`, `m`, `ctx`, `g` or fixed memory, never only in its own heap; else the next one does not have it.
- A kernel that falls gives its world to the next one (`fell-take`, `kernel/x86/over.ki`): what it knows must lie there as above, and where it does something for a slot or a form, `nt` 766 or 767 says so (`fell-end` ends that one).
- The files of Ki that `kic` reads beside a program (`*-start.ki`, `linux.ki`) come with the image, in the second half of `out/roots.bin` (0xC23C0000, `first-files`): `kic` and they must be of one version.
- The start (boot.s) is that of Ki changed by `x86/boot.py`; words 40 to 46 of what the loader tells are its own, 20 to 39 the kernel's (`kword`).
- The store of the tables and objects is seen through a window (`fam-at` in `kernel.ki`): its files are only added to, and none that someone looks at can be removed or cut (`file-seen?`, EBUSY). A region that had a window is followed by `(st-away)`.
- What the journal holds in memory may leave it at any `unit-pa` (`kernel.ki`): keep no address from one over another.
- kios writes only to a disk marked `kidisk0`; do not weaken this.
- On a PC with memory enough the frames are two pieces (`frames-plan`, nt 713 to 716): a loop over nt 620 to 621 alone misses the first. A model claims its part from the frames (`model-claim`) and gives it back (`model-let`).
- The pause (`pause-do`, `pause-back`; docs/power.md): what the kernel knows must lie in `kst` or in the memory `pz-world` copies, else it is lost at `(poweroff)`; an `nt` that belongs to the machine and not to the world goes into `nt-own?`.
- An update hands the world over in memory (`hand-do`, `hand-take`): if `kst`, the numbers in `nt` and `hs`, the kernel's tables or the record of a slot change their meaning, that is another form: the next number in `world-now`, its line first in `world-form`, and the step from the old form in `world-turn` (`kernel.ki`), or the new system reads the old one's memory wrongly.
- While `lock` (boot.s) changes the page tables the other processors run: what they run must never lose its right to run, not for an instant (`x86/boot.py`).
- `keep` writes over a boot file only if it looks like kios.
- `out/update.pem`, `out/owner.token` and what else is in `out/` is not in git, and not to be deleted, printed or committed: without the first a running machine takes no more updates.
- Where the files of the journal's area begin (`jx` 8) must be on the disk before a row or an entry that names one: the world goes there by `files-first`, never by `snapshot` alone.
- Telegram is only read: no method that writes goes into `lib/telegram/telegram.tl`.

What Ki lacks, or gets wrong, goes to its own repository, with the shortest example.
