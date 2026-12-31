# The doors

`(service door (door-serve 80))` lets the world be reached over the network, by those who have a token:

```
ki> (adapter "imap" "mail" "outbox")
its token, shown only now: …
```

`imap` may add to the journal `mail` and read `outbox`, nothing else; what it adds bears its name. Only the hash of the token is
kept. `(adapter "owner" "*" "*")` is the owner, who may do all; `(adapter-off "imap")` ends a token. A program outside sends the
requests above to `POST /world` with the head `Authorization: Bearer TOKEN`, and waits for what is new without asking over
and over: `{"do":"wait","records":N,"seconds":25}`. The owner opens `/` in a browser and gives the token once: a talk with the
resident, the drafts that wait for a yes, all journals, search, the services and settings of the system, and the sections of the programs on top
([panel.md](panel.md)). The server of the
model (port 8080) asks for a token too, as soon as there is one.

The door itself is HTTP: with `(service https (https-serve 443 80 "ADDRESS NAME"))` beside it ([tls.md](tls.md)) nobody on the way reads the
token. The certificate is the machine's own; compare its SHA-256 with that in `(service-log https)` once.

**Files.** `POST /file` with the same head and the bytes as the body, of any length, puts them on the disk as they come and answers `{"file":"PLACE-BYTES-SHA256"}`: the value for a field of the
type `file` of an entry. `GET /file/photos:3/image` gives back what the field `image` of the entry `photos:3` keeps, to one who may read the journal `photos`; `GET /file/stock:milk/image` that of a row of a table.

**Keys.** The owner gives a key to keep with `POST /key` and `{"host":"api.example.com","key":"…"}`. It becomes the file `/key/HOST`, and
the kernel lets only the program of the service named `resident` read it: not the shell, not another service, not a skill, not an
adapter. A key for another service has its name before it, `{"host":"SERVICE/NAME",…}`: it is the file `/key/SERVICE/NAME`, and only that service reads it. The resident sends it by TLS to that host only. Any program may put another key in its place.

**What comes from outside gives no orders.** An entry an adapter wrote, or one written because of such an entry, ends with
`"outside":true`: the kernel knows who wrote it, whatever its fields say. An adapter may `change` only what it wrote itself, and never
writes the settings, tasks, triggers, notes, skills, spaces, pages or outbox.

**The shell.** `POST /ki`, for the owner only: the body is a form of Ki, done as if it were typed at the console; the answer is what kios says to it. `tools/ki.py` sends the forms of a file.

**The machine.** `POST /sys`, for the owner only: `{"do":"services"}`, `log` (with `name`), `machine`, `files`, `again` (start it anew). These go by the shell. Two do not, and answer when it is held by a form that does not end:
`{"do":"now"}` tells what each processor and each form is at, `{"do":"stop"}` ends the forms that are being done (`python3 tools/ki.py ADDRESS TOKENFILE now`, or `stop`). Forms are done side by side, each as long as it takes, and the answer
is all that it said. `GET /app.js` gives the
sections of the programs on top.
