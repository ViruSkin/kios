# A program on top of kios

kios is the system: the kernel, the journals, the doors, the resident that works for somebody. Who that resident is, what journals it keeps and what the
owner sees belongs to a program on top. It is a directory with an `app.json`, in this repository or anywhere else, and it is built into the image.
[apps/assistant](../apps/assistant) is one, small enough to read whole: a personal assistant with people, places, todos and events.

```sh
APP="apps/assistant" sh build.sh                 # one program
APP="apps/assistant ../my-agent" sh build.sh     # one that builds on another: they go in this order
echo "apps/assistant ../my-agent" > .app         # what APP is when it is not given (not in git)
```

## app.json

```json
{"name": "my-agent",
 "about": "what it is",
 "modules": ["mine"],
 "pages": ["mine.js"],
 "services": ["(service resident (resident))"],
 "roots": ["roots.pem"],
 "utc": 60}
```

- `modules`: files `NAME.ki` of the directory. They come after the library of kios and see all of it; a definition is to stand before what uses it.
  A comment at the top of the file is what `(modules)` and `apropos` say of it.
- `pages`: files of `pages/`, JavaScript, the sections it adds to the panel ([panel.md](panel.md)).
- `services`: what a machine begins with when its image is made by `x86/server.sh`. Of two of one name, the last one counts.
- `roots`: more certificates (PEM) the machine is to trust, beside those of `lib/crypto/roots.pem`.
- `utc`: how many minutes the local time of the owner is ahead of UTC.

All but `name` may be left out.

## What a module does

A program of this kind is mostly a function that makes the machine its own. It is called once at the shell, and again after an update; what is there stays:

```
(publish (defn mine-new :doc "Make this machine mine." :in () :out (n u64) :eff (div io fs heap (err oom))
  :body (do (let ((z (world-new))) ())
    (journal-need "plants" "The plants of the greenhouse, one entry a plant." "{'name':'text*','watered':'date','every':'int days between'}")
    (let ((z (setting-new "persona" "You look after a greenhouse. ..."))) ())
    (let ((z (setting-new "look" "The plants: {\"do\":\"find\",\"journal\":\"plants\",\"limit\":100}"))) ())
    (world "{'do':'add','journal':'tasks','key':'round','fields':{'text':'Say which plants need water today.','due':'2026-01-01 08:00','status':'open','every':1,'space':'home'}}"))))
```

- `(world-new)` makes the journals the resident needs; `(journal-need NAME ABOUT FIELDS)` one of yours, or gives it the fields it has not yet.
  What a journal and its fields are *about* is what the resident goes by: it is told these words, and nothing else about your journals.
- `(setting-new NAME VALUE)` writes a setting if there is none of that name: `persona`, `look`, the `say-` words ([resident.md](resident.md)).
- A `key` on an entry makes it safe to write twice.
- Fields named `start`, `born`, `due`, `status` and `every` put an entry into the agenda, whatever the journal is called ([journal.md](journal.md)).

Bringing in what happens outside (mail, sensors, a messenger) is a service of the program, or an adapter: a program on any machine with a token of its own
([doors.md](doors.md)). Either way let it write `by`, or come through a door: the resident takes no orders from what somebody else wrote.

A service may have secrets: the owner gives them with `POST /key` as `SERVICE/NAME`, and the kernel lets nobody but that service read them.
