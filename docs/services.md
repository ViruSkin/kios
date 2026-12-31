# Services, and a server of HTTP

A service is a program that is to keep running. It is described once, and kios starts it at each start of the machine:

```
ki> (service web (http-serve 80 http-site))
ok, starting: (services) shows it
ki> (services)
web: running  (service web (http-serve 80 http-site))
ki> (service-log web)
GET /
  200
```

- `(service NAME EXPR)`: EXPR (of type `u64`) is compiled on the world and run. The form is kept in `/services.ki`,
  which goes into the snapshot. One of a name there is takes its place. There may be as many as the memory holds.
- `(poweroff)` switches the machine off with its whole memory kept, `(restart)` starts it again the same way ([power](power.md)).
- `(machine)` says how the machine is: the version of kios, its address, frames, connections, jobs, free memory, how long it is up.
- Stopped by an abort or a fault, it is started again after 1 s, then 2, 4, … 64 s (1 s again once it ran a minute);
  come to its value, it has ended, until the next start of the machine.
- `(service NAME :every 60 EXPR)`: EXPR is run now and then each 60 seconds (from start to start; at once if it took
  longer), whether it came to its value or stopped. Between its runs it takes no process.
- When a definition a service uses changes, or the system does (an update), nothing is stopped: see the next part.
- What it prints is kept, the last MiB: `(service-log NAME)`. It has no limit of processor time; of memory only one that `:limit` sets.
- `(service NAME)` takes it away. All these can be written to `/ki` too, so the agent keeps services as well.

A program waits with `(sleep-ms 500)`, or `(sleep-until t)` for a time `t` of `os-clock` (nanoseconds since the start): it
sleeps, the processor is free for others, and it does not count towards the limit of time. A thread of `par` sleeps alone.
Under it is the file `/dev/until/T`: to open it takes until the time T.

## New code, and nothing stops

When a definition of the session changes, each service whose form names one is compiled again; after an update of the system, every service; and `(service NAME EXPR)`
given again compiles that one. The program that runs goes on meanwhile. If the new code does not compile, it goes on with what it has, and `(services)` and the log say so;
the next change tries again. If it compiles:

- **A service that listens at a port**: the new program starts beside the old one. The moment it listens, the port is its own, with the connections that wait there; the old
  one takes no more, finishes those it has, for as long as they take, and ends. No connection is refused or cut. If the new program stops before it listens, the old one serves on.
- **Any other** (a loop, one with `:every`, and a driver, whether it listens or not: two at one device would be the end of it): there must not be two of it, so the new code waits. The program asks `(new-code)` where it has nothing half done, and
  comes to its value when that is `true`; the new code runs at once. One that never asks goes on as it is, and `(services)` says that its new code waits. `(service NAME EXPR)`
  does not wait: the program is ended when the new code is compiled, not before.

```
(defn watch :in () :out (n u64) :eff (div io fs heap (err oom)) :body
  (loop () (do (look-once) (sleep-ms 1000) (if (new-code) 0 (recur)))))
```

What a program had in its memory ends with it: what the next one is to know goes into a table, a file or a value that lives ([below](#a-server-of-http)).
If the form of that changes, the new code turns the old form into its own when it starts: it is the one that knows both. A server's old program still writes while it finishes,
so there the new form has to be one the old code can live with, or lie under a name of its own.

## A server of HTTP

`web.ki`, in every session. `(http-serve PORT site)` listens and gives each connection to the function `site`;
`http-site` serves the files whose names begin with `/www/` (`(put-file "/www/index.html" "<h1>Hi</h1>")`), and a page
of kios as long as there is no `/www/index.html`. `run.sh` gives port 80 of kios to http://127.0.0.1:8088 of this
machine, and to it only (`KIOS_WEB` names another port). Pages of one's own are a function of the world:

```
ki> (defn greet :in () :out (s (& static str)) :eff () :body "hello from kios\n")
ok
ki> (defn site :in ((c u64)) :out (st u64) :eff (div io fs heap (err oom)) :body (region r
      (let ((b (new-arr r 8192 (the u8 0)))) (let ((n (http-request c b)))
        (if (http-is b n "GET /hello") (http-text c 200 "text/plain" (greet)) (http-file c b n))))))
ok
ki> (service web (http-serve 80 site))
ok, starting: (services) shows it
```

Define `greet` again, and the page changes, with no connection lost. A request that makes `site` abort loses its connection, and only that
one: the thread stops for good, the others finish their answers (for 5 minutes at most), and meanwhile the service is
started again in a new process, which takes over the port and those that wait at it. (An abort in a `par` inside of `site` is of another
thread: that request's connection is closed only when the others are done.) Each connection is served by a thread of its own (each request in a region of its own), so one that is slow
does not hold the others: there are 8 threads to begin with, and when all of them are busy, more are made, twice as many each time. HTTP/1.1 with `Connection: close`. In
`(service-log web)` the lines of a request begin with the number of its connection: `#4 GET /hello`, `#4 200`.

An answer that takes long to make can be sent as it comes, as servers of language models do: `(http-stream c 200
"text/event-stream")` sends the head, `(http-event c b n)` each piece as a server-sent event (`data: ...`; `(http-chunk c
b n)` sends the bytes as they are, for any other type), `(http-stream-end c)` the end. A piece is sent at once. When one
gives `false` the client is gone, and `site` can stop. If `site` aborts halfway, the client sees that the end is missing
(chunked, HTTP/1.1). A stream holds its thread until it ends.

**A function replaced while it serves** (`live.ki`). `(service web (http-live 80 "site"))` serves with the function `site` of the session.
Define `site` again (and what it uses), then `(live "site")`: it is compiled, and the running service takes it in within a quarter
of a second. No connection is lost, nothing is started again; what does not compile is said, and the service goes on with what it has.
A service whose form names no definition of the session is not compiled again when they change.

Any other service lives so with `(service NAME (live-serve "step"))`: `step`, a function `(u64) -> u64` of the session, is called again
and again with what the call before gave, and gives how many ms to wait before the next one; `(live "step")` replaces it between two calls.

New code is on trial for its first 8 calls. If the program is stopped in one of them, the service begins again with the last code that
passed, and says so in its log; `(live-state "step")` tells whether the one that serves has passed.

```
ki> (service-log clock)
one one one live: step
two aborted at line 1 (an overflow, an index out of bounds, a division by zero or a cast out of range)
stopped; started again in 1 s
live: step was stopped in its trial; the one before it serves again
one one one
```

**Values that live** (`lib/kept.ki` of Ki). A type declared by `deflive` has values that all programs and services share by a name, with no
file format and nothing to parse; one works on it at a time, and a program that is stopped in the middle changes nothing:

```
ki> (deflive tasks (enum (nil) (cons (own (arr u8)) (own tasks))))
ok
ki> (try (do (kept-put tasks "/kept/tasks" tasks.nil) 1) (catch (e kept-bad) 0))
= 1
ki> (try (with-kept tasks "/kept/tasks" t (match t (tasks.nil (the u64 0)) ((tasks.cons a r) (len a)))) (catch (e kept-bad) 0))
= 0
```

`(kept-as OLD NEW "/kept/tasks" x body)` makes of a kept value one of a new type while the system runs.

**HTTPS** (`tlsd.ki`). `(service https (https-serve 443 80 "192.168.1.20 kios.lan"))` takes connections in TLS 1.3 at port 443 and gives
what they say to the service at port 80 of this machine, whichever it is: the door, the model, a site. The names are those of its
certificate, which kios makes and signs itself at the first start (`/etc/tls.key`, `/etc/tls.der`); its SHA-256 is in the log of the
service, and a client that keeps the certificate trusts this machine alone. For one of an authority put the two files there and give
`""` for the names.

A machine reaches itself at 127.0.0.1.

## Utilities

`util.ki`, a module of the library, has the utilities of the world, each a function called as a form:

```
ki> (ls)
   1521428  sys  /bin/kic
    444008  sys  /lib.kil
    119966  sys  /etc/roots.der
       577       /example.html
= 4
ki> (wget "https://example.com/" "/example.html")
200, 577 bytes
= 200
ki> (doc "https-get")
(defn https-get
  :doc "What is at the address url; redirects are followed, 10 at most, but none from https to http. Raises https-fail."
  :rgn (r a) :in ((url (& a str))) :out (p (& r (https-answer r))) :eff (fs io div heap (alloc r) (err oom) (err https-fail))
= 1
```

- `(ls)`: each file, its length and kind (`sys` frozen with the system, `ker` kept by the kernel, both read only).
- `(cat path)`, `(put-file path text)`, `(cp from to)`, `(rm path)` (0, or the error: 2 no such file, 30 read only).
- `(wget url path)`: a page (https or http, the certificate checked, redirects followed) into a file.
- `(doc name)`: the head of a definition of the world (`:doc`, `:in`, `:out`, `:eff`), the session's or the
  library's; `(apropos word)`: the definitions whose names hold `word`, with their module and the start of their
  `:doc`. The world describes itself: they read the heads in `/world.kil`.
- `(ssd-wget url name)`: a big file from the web straight into the store on an SSD ([hardware.md](hardware.md)).
- `(modules)`: the modules of the library, in order, each on those before it (sys, lib, crypto, pki, tls, https,
  util, web, float, buf, bytes, fmt, map, vec, json, model, llama, spec, agent), how many definitions each has, what it is and the modules it uses, then the session; `(funs "tls")`: the
  definitions of one module (`"session"` for the session's). `build.sh` begins each module with a definition
  `module-NAME` whose `:doc` is the comment at the top of its file (`(doc "module-tls")`); `:w` shows the modules on
  its first line.

```
ki> (modules)
sys        6  The calls the kernel takes, as kic names them for Linux; first in the li...
lib       37  What kios puts into every session at its start: helpers for bytes and co...  (uses sys)
crypto    46  What TLS 1.3 needs, in Ki: SHA-256, SHA-384, SHA-512, HMAC, HKDF; X25519...
pki       57  What a client needs to trust a server, with crypto.ki: numbers of many w...  (uses lib crypto)
tls       29  A client of TLS 1.3 (RFC 8446) over a connection, with crypto.ki: the ke...  (uses sys lib crypto pki)
https     22  HTTP/1.1 as a client, over TLS 1.3 (tls.ki: the server checked) or plain...  (uses sys lib pki tls)
util      51  The utilities of the world, for the shell and for the agent  (uses sys lib https)
web       27  A server of HTTP/1.1, for a service of kios: (service web (http-serve 80...  (uses sys lib pki https util)
spec       1  SPEC.md of Ki as a string (spec-text), for the agent.
agent     22  An agent in kios  (uses sys lib spec)
session    2  the definitions of this session (:w)
= 11
ki> (uses "hyp")
hyp uses:
out-n  util
sq  session
= 2
ki> (used-by "sq")
sq is used by:
hyp  session
= 1
```

- `(uses "name")`: what a definition uses of the world, each with its module; `(used-by "name")`: what uses it, in the
  library and in the session. For the library they read `world-deps`, which
  `build.sh` makes from the sources of the modules (a line for each definition: its module and the definitions of
  the library it names; and the modules each module uses, which `(modules)` shows); for the session, the forms of
  `/session.ki`, the session as the kernel keeps it for programs (with a disk or without).

There are no directories: `/` lists every file but those of the jobs (`getdents64`; kios puts the length of a file in `d_ino` and its kind
in `d_off`), and `unlinkat` removes one, not one of the system or of the kernel.
There may be as many files as the memory holds, each as long as it holds, with names of up to 255 bytes. A file lies in frames wherever they are free, and is found by the hash of its name; the frames of one that is removed are free at
once. A snapshot writes only what changed since the last one, and never over that. `read` and `write` copy a page
of the program at a time, 8 bytes at a time where they line up: 24 MiB are written or read in about a second.
