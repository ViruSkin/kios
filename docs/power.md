# Off and on: a pause

The world lives in memory. The computers of today lose their memory without power, so before the power goes off the memory is copied to the disk, and at the next start it is put back, one to one.
For who lives in it, off and on is a pause: only the clock tells.

```
ki> (poweroff)
ok: 251 MiB of memory go to the disk, then the power goes off; at the next start all goes on
```

- **What goes on:** every program at the instruction it stood at, with its memory, threads, open files and what it waits for; services, forms that are being done, what was typed and not ended; files, tables, objects, journals; a model.
- **`(restart)`** does the same and starts the machine again at once. With a new system waiting (`tools/update.py`) nothing goes to the disk and the machine is not started again: the new system takes the world over in memory ([below](#an-update)).
- **Time.** Who sleeps for a minute sleeps the rest of the minute after the pause (`os-clock` stands still while the machine is off). The time of day is right at once.
- **The journal `power`** gets an entry each time: `off`, `on`. After a sudden loss of power or a machine that stood still `off` is the time of the copy it goes on from.
- **Connections** stay as they were on this side. The other side may have given up meanwhile; the program sees that as with any connection.
- **Devices** begin anew: their own memory lost its power too. The kernel sets its card and disk going by itself. A program that is a driver ([hardware](hardware.md)) reads `(info 401)`: another number than before means that
  the machine was off, and the device is to be started again. The memory it shares with the device comes back as it was.

## An update

The new system is put into memory beside the one that runs. That one waits for what is being compiled (10 s at most), stops all processors and the devices that write to memory, and leaves its numbers with a sum over them; then it jumps. The new one finds them, leaves the memory
of the world as it lies, takes the numbers and enters the scheduler. A second or so goes by. Programs, threads, connections and models go on; a card that a program drives goes on too, and `(info 401)` stays the same number. The session is compiled again for the new library.

The line `kios: the world lies in form 1;` (`world-form` in `kernel/kernel.ki`) says what the kernel's numbers and tables mean. If a version changes that, its number is the next one (`world-now`), it has the lines of all forms before it too, and `world-turn` makes the old form into the new one
at the moment the world is taken over: programs and connections go on. The system that hands the world over looks for its own line in the new one. If it is not there, or the new system is older than this way, the world comes from the disk, as after a loss of power: programs begin anew. The same if the
new system fails on trial and the one before it is started again.

## Where the copy lies

In the partition `kios-pause`, which `x86/live.sh` makes on a stick (`PAUSE=16`, in GiB: as much as the machine has memory), or, if there is none, in what the journals leave free on the disk. Only memory in use is written; pages that are all 0 are only named. If there is no room,
`(poweroff)` says so and nothing happens.

A copy is used once. The start takes it only if it is whole (it has a sum), of the same system, for memory that is free at the same place, and if the disk was not written to since. Else the start says why, and the world comes from its files and journals: tables, files, journals and
definitions as they were, the services begun anew. The same happens when the power goes without `(poweroff)`: then the last second is lost, and what programs had in memory alone.

If the firmware does not let go of the power, the screen says `the power may be switched off now`: the copy is on the disk by then.

## How it works

`pause-do` in `kernel/kernel.ki`. Between two turns of the scheduler, with all processors stopped, the kernel is nothing but its numbers (`kst`) and the memory behind them. So the copy is these numbers and the pages in use, and coming back (`pause-back`) is an ordinary start of the kernel that,
instead of making a world, puts the pages back, takes the numbers, and enters the scheduler. What belongs to the machine (cards, rings, the port of the disk: `nt-own?`) is that of the new start. Sector 2 of the disk says where the copy is; it is emptied before the world goes on.

Which memory was written to, the processor marks (x86-64): in the tables of each program by pages of 4 KiB, in those of the kernel's window too, once it wrote to the piece of 2 MiB around it (`window-split`, `marks-do` in `kernel/x86/over.ki`; 10 GiB of such pieces at most, the others count whole). What a device writes by itself has no
marks; what the kernel has the disk read into memory is marked by the kernel.

With a partition of its own for the pause (`kipause0`) these pages go to the disk while all goes on (`copy-tick`, `cp-*` in `kernel/x86/over.ki`): first all of the memory, a little at a time, then every 2 seconds what was
written to since. All processors stop only to put the last pages aside in memory, with the numbers of the kernel, so that the copy is of one moment. A page goes to a place the last whole copy does not use, and the
head, written last, makes the new copy the whole one. `(marks)` says what the last look found and how the copy stands. When all had to stand for long, the next copy is taken later: a hundredth of the time at most goes to that.

The start takes the last whole copy (`copy-back`) if it is of this system and this memory and the disk was not written to since by the journal or the files (`disk-sum`): then all goes on from that moment. Else the world comes from
its files and journals. What lies in the memory shared with devices (`hw-ram`) is not in the copy: a driver sees that the world came back, as after a pause.
