# Tables: what is so now

A [journal](journal.md) keeps what happened, for good. A table keeps what is so now: a row of it is changed and removed, and what it said before is gone. Settings, counters,
sessions, stock, how far a program has come: a table. What happened, and is to be known later: a journal.

| | A journal | A table |
|---|---|---|
| One of it | an entry, `todos:3` | a row, `stock:milk` |
| Its name | the next number | any text you choose, or a number given to it |
| Change | another entry, the first one stays | the row itself |
| Take away | no | yes |
| Answered from memory, the disk a second behind | yes | yes |
| Fields, types, indexes, conditions | the same | the same |

## Use

```
ki> (table "stock" "What is in the kitchen now." "{'what':'text*','left':'int','until':'date*'}")
{"table":"stock","fields":3}
ki> (world "{'do':'put','row':'stock:milk','fields':{'what':'Milk','left':2,'until':'2027-01-03'}}")
{"row":"stock:milk","version":1}
ki> (world "{'do':'put','row':'stock:milk','plus':{'left':-1}}")
{"row":"stock:milk","version":2}
ki> (world "{'do':'get','row':'stock:milk'}")
{"row":"stock:milk","version":2,"at":"2026-12-30 09:12:40","what":"Milk","left":1,"until":"2027-01-03"}
ki> (world "{'do':'find','table':'stock','where':{'until':{'to':'2027-01-05'}},'order':'until'}")
```

The same requests come in at the door, `POST /world` ([doors](doors.md)). An adapter reads and writes the tables named in its lists, as it does journals; what it writes bears its name (`by`) and the mark
`outside`.

| Request | What it does |
|---|---|
| `table`: `name`, `about`, `fields` | defines a table, or gives it more fields. The definition is an entry of the journals, so it stays; the types are those of a journal |
| `put`: `row`, `fields` | makes the row, or changes these fields of it; `null` empties one. With `table` in place of `row`, and no `key`, the row gets a number for a name |
| `put`: `row`, `plus` | adds to numbers (`int`, `money2`, `decimal`). Those who count at the same time lose nothing |
| `if`: a version, in `put` and `remove` | only if the row still has that version; `0`: only if there is no such row |
| `remove`: `row` | the row is gone |
| `all`: `of`, a list of `put` and `remove` | all of them, also in different tables, or none |
| `get`: `row` | one row |
| `find`: `table`, `where`, `order`, `limit` | as in a journal. `prefix`: the rows whose name begins so; `after`: those behind this name, to go on page by page. The last line says if there are `more` |
| `since`: `table`, `version`, `seconds` | the rows put after that version, in that order; with none it waits up to 25 s for one. The last line has the version to ask after next. A row that was removed is not told |
| `tables` | all tables, how many rows each has, their fields |

A version is one number for all tables, larger with each change.

## Links

A row may name an entry of a journal (the type `ref`: `people:3`), and the entry has to be there. To name another row write its name as a text, `stock:milk`; nobody checks that it is there.

## Files

A field of the type `file` is that of a journal: the bytes lie on the disk as they are, the row says where, how long they are and their SHA-256.

```
ki> (table "stock" "What is in the kitchen now." "{'image':'file its photo'}")
$ curl -H "Authorization: Bearer TOKEN" --data-binary @milk.jpg http://ADDRESS/file
{"file":"PLACE-BYTES-SHA256"}
ki> (world "{'do':'put','row':'stock:milk','fields':{'image':'PLACE-BYTES-SHA256'}}")
$ curl -H "Authorization: Bearer TOKEN" http://ADDRESS/file/stock:milk/image > milk.jpg
ki> (world "{'do':'find','table':'stock','where':{'image':'SHA256'}}")
```

In the shell `(file-in "/a.jpg")` and `(file-out "stock:milk" "image" "/a.jpg")`. A place where no file lies is refused. A file is never changed or taken away: a row that is removed, or names another file, leaves the old one where it was.

## How it is kept

All tables are one ordered map in the files `/state/…` (`lib/world/store.ki`, `table.ki`). Nothing in it is written over: a change puts new nodes behind the others, and then 64 bytes say where the root is now. A program that reads
sees these files where they lie in memory, through one window on all of them ([kernel](kernel.md#a-window-on-a-family-of-files)): nothing is copied.

- **All or nothing.** The root is written last, at once. No one sees half a change, nor does the disk.
- **Who reads waits for no one**, and sees one state from the first row to the last. Those who write go one after another.
- **Nobody waits for the disk.** It gets what is new, a second later. When the power goes, the last second is lost, and the tables are as they were at one moment before it.
- **Old versions go by themselves**: when two thirds of the files are old, and they have more than 4 MiB, what is alive moves to new ones. The change that sets this off waits for it.
- **What kios 0.2 and 0.3 kept** is made anew at the first request, and left as it was until the first such move: if the update is undone, the older one finds its tables as they were at the update.
- **An index** (`*`) is used for a value, for `from` and `to`, and for `order`; not for `decimal` and `data`, which are looked through.

In qemu (x86-64, four processors): a change takes 3 ms, 20 000 rows in lots of 2000 take 6 s, a row by its name or by an index among 20 000 comes in 4 to 8 ms with HTTP, a search in a text without an index takes 0.17 s.

## Files, for a program that wants its own format

- A file opened with `O_SYNC` (`os-open` with 1052738: read, write, make it) goes to the disk within a second of an `os-write`, and with it all other files as they are at that moment. The program does not wait.
- Any other file goes to the disk with the next snapshot, a minute after it was closed at the latest.
- Of a file that only grows, the disk gets what was added.
- `/dev/state` gives the number of writes with `O_SYNC` so far; read again, it waits for the next.
- A value of a type of Ki kept under a name: the module `kept` (`with-kept`), in a file as any other.
