# Off and on: a pause

The world lives in memory. The computers of today lose their memory without power, so before the power goes off the memory is copied to the disk, and at the next start it is put back, one to one.
For who lives in it, off and on is a pause: only the clock tells.

```
ki> (poweroff)
ok: 251 MiB of memory go to the disk, then the power goes off; at the next start all goes on
```

- **What goes on:** every program at the instruction it stood at, with its memory, threads, open files and what it waits for; services, forms that are being done, what was typed and not ended; files, tables, objects, journals; a model.
- **`(restart)`** does the same and starts the machine again at once. Only with a new system waiting (`tools/update.py`) do programs begin anew: they come from the files and journals then.
- **Time.** Who sleeps for a minute sleeps the rest of the minute after the pause (`os-clock` stands still while the machine is off). The time of day is right at once.
- **The journal `power`** gets an entry each time: `off`, `on`.
- **Connections** stay as they were on this side. The other side may have given up meanwhile; the program sees that as with any connection.
- **Devices** begin anew: their own memory lost its power too. The kernel sets its card and disk going by itself. A program that is a driver ([hardware](hardware.md)) reads `(info 401)`: another number than before means that
  the machine was off, and the device is to be started again. The memory it shares with the device comes back as it was.

## Where the copy lies

In the partition `kios-pause`, which `x86/live.sh` makes on a stick (`PAUSE=16`, in GiB: as much as the machine has memory), or, if there is none, in what the journals leave free on the disk. Only memory in use is written; pages that are all 0 are only named. If there is no room,
`(poweroff)` says so and nothing happens.

A copy is used once. The start takes it only if it is whole (it has a sum), of the same system, for memory that is free at the same place, and if the disk was not written to since. Else the start says why, and the world comes from its files and journals: tables, files, journals and
definitions as they were, the services begun anew. The same happens when the power goes without `(poweroff)`: then the last second is lost, and what programs had in memory alone.

If the firmware does not let go of the power, the screen says `the power may be switched off now`: the copy is on the disk by then.

## How it works

`pause-do` in `kernel/kernel.ki`. Between two turns of the scheduler, with all processors stopped, the kernel is nothing but its numbers (`kst`) and the memory behind them. So the copy is these numbers and the pages in use, and coming back (`pause-back`) is an ordinary start of the kernel that,
instead of making a world, puts the pages back, takes the numbers, and enters the scheduler. What belongs to the machine (cards, rings, the port of the disk: `nt-own?`) is that of the new start. Sector 2 of the disk says where the copy is; it is emptied before the world goes on.
