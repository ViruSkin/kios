# The journal

What happens in the world is kept in journals: records are added, never changed, never taken away. There is no call for
it; not a program, not the shell, not the agent can do it.

- A program gives the kernel a batch of records (`/dev/journal`). The kernel checks them against the fields their journal has,
  gives each its number, its time, the record it follows from (`cause`), and a SHA-256 over its bytes and the hash of the
  record before it, and the call returns: it is kept, in memory. The disk is written behind, a second later, and nobody
  waits for it. When the power goes, what came in the last second is lost; what is older is there, and a batch is there whole or not at all. (`:save` waits until the disk has all.)
- A record may have a key: written a second time, it is the first one that is answered. Who brings mail can begin again
  from anywhere.
- The journals are one log on the disk, behind the snapshots, as it is: neither packed nor encrypted. It grows as long as the disk has
  room. There may be as many journals as it holds, each with up to 32 000 fields. What is written at once, all or nothing, may be as long as a 128th of the memory (64 MiB on a machine with 8 GiB; at least 1 MiB). The memory holds the last month of it, and of the older as much as fits (on a machine with enough memory: all);
  what is not there is read from its place on the disk when it is asked for, and stays. The table of the indexed values is on the disk too, so that an old entry is found without a search.
- A start does not read the log: every 64 MiB, and a minute after the last entry, the kernel writes down what it has to know, and a start reads (and
  counts the hashes of) only what came after that. A cut end (the power went while it was written: the disk says how far it was told all) is dropped; damage before the end is not: the records before it
  can be read, nothing more is written, and the console says so. `(journal-check)` counts every hash from the first record on (10 MB a second).
- Large things (photos, recordings, films) do not go into the log: they lie on the disk behind it as they are, and an entry says where, how long, and their SHA-256 (the type `file`).
- Programs read it as the file `/journal`, mapped: a window of 512 MiB in which the kernel shows the pieces of the log and of the table they ask for (`av` in `jour.ki`; the top of the journal's part of `kernel.ki`).

`jour.ki` is what one uses. A request is JSON, written in the shell with `'` for `"`; so are the lines of the answer:

```
ki> (journal "todos" "The owner's things to do." "{'title':'text','due':'date by when','status':'symbol* open, done, cancelled'}")
{"journal":"todos","fields":3}
ki> (world "{'do':'add','journal':'todos','fields':{'title':'Pay the rent','due':'tomorrow','status':'open'}}")
{"entry":"todos:1"}
ki> (world "{'do':'change','entry':'todos:1','fields':{'status':'done'}}")
{"entry":"todos-changes:1","changes":"todos:1"}
ki> (world "{'do':'find','journal':'todos','where':{'due':{'to':'2026-12-31'}},'order':'due'}")
{"entry":"todos:1","at":"2026-12-23 16:15","title":"Pay the rent","due":"2026-12-24","status":"done"}
{"found":1,"shown":1}
```

- Types: `int`, `money2` (exact, 2 digits after the point), `decimal`, `time`, `date`, `text`, `symbol`, `bool`, `ref` (an
  entry, `people:3`), `data`, `file`; `*` after one gives the field an index. A journal can get more fields later, not lose one.
- A value of a field with an index is found by the index, also where entries change. A change is an entry of its own (`todos-changes`); `find` and `entry` show what is so now, `history` how it came to it.
- `find` (`where`: a value, or `from`, `to`, `has`, `not`, or null; `order`, `limit`), `total` (a sum and a count, `by` a field),
  `search` (a text in all journals), `entry` (with what refers to it, the first 50, or as many as `limit` says), `history`, `after` (what came after a number), `journals`.
- `{"do":"agenda","from":…,"to":…}` gives what the days have, in their order, and knows no journal by name: it goes by the fields. `start`, a time:
  an event; `born`, a date: a birthday; `due`, a date or a time, with `status`: a todo that is still open, the late ones first. With `every`
  (day, week, month, year) it comes again; a todo with `every` that is done makes the next one by itself.
- A `file`: `POST /file` with the bytes as the body, of any length, answers `{"file":"…"}`, the value for the field; `GET /file/photos:3/image` gives it back. In the shell
  `(file-in "/a.jpg")` and `(file-out "photos:3" "image" "/a.jpg")`; for programs `disk-from`, `disk-to`, `disk-of`. `"where":{"image":"SHA256"}` finds the entry by the hash alone. A field of a [table](tables.md#files) does the same.

100 000 entries of a bank, 25 MB: a sum by category takes 0.35 s, a search in the text 0.13 s, an entry is added in 2 ms (qemu, x86-64).

A journal larger than the memory it has (240 MB, room for 173; qemu, x86-64): an entry of 100 KB by an indexed value, not in memory, takes 14 ms through the door, a count by an indexed
value 4 ms, a start 0.1 s, a search in all texts 1.5 s. The hashes take the most of the time to write: 10 MB a second.
