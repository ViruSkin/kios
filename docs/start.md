# First steps

From nothing to an agent that lives in its own system. Everything happens in qemu until the last section; nothing touches your machine but the folders you clone.

## 1. Build

You need Linux on x86-64 with `qemu-system-riscv64`, Python 3 and `xz`. For the version for real machines also `clang` and `objcopy`, and for a stick `sfdisk`, `mkfs.fat` and `mtools`.

```sh
git clone https://github.com/ViruSkin/kilang
git clone https://github.com/ViruSkin/kios
(cd kilang && sh examples/build.sh)
```

That makes the compiler `kic` from the seed in the repository. The build of kios also wants `ki-check`, the checker that is proved in Lean: take it from the
[release of Ki](https://github.com/ViruSkin/kilang/releases) of the same version and put it into your `PATH`, or build it (`cd kilang/proof && lake build`, needs Lean 4). The versions of `kic` and `ki-check` have to be the same.

```sh
cd kios
APP=apps/assistant sh build.sh
sh run.sh
```

`APP` is the program on top; without it there is the bare system. The build takes a minute, most of it for the proofs. Then:

```
kios: 0.1.0, written in Ki 0.57.0
…
harts: 4 (hart 0 the kernel's, 3 to run programs)
lib.kil: 2582004 bytes, 1515 functions
ki>
```

## 2. The shell

What you type is Ki. A definition is checked, compiled and kept; an expression is compiled and run, and its value printed:

```
ki> (defn sq :in ((x u64)) :out (r u64) :eff () :body (* x x))
ok
ki> (sq 12)
= 144
```

`:in` and `:out` are the types, `:eff` what the function may do besides giving a value: `()` nothing at all. Say something that does not hold, and it is refused with a report:

```
ki> (defn bad :in ((x u64)) :out (r u64) :eff () :body (* x true))
(rejected
  :diags ((diag
            :code E-TYPE-MISMATCH
            …
```

Look around with `(modules)`, `(funs "util")`, `(doc "wget")`, `(apropos "file")`, `(ls)`. `:q` ends kios. What you defined is there again at the next `sh run.sh`: the world is kept in `disk.img`.

## 3. The world

What happens is written into journals. The assistant brings some:

```
ki> (assistant-new)
{"journal":"settings","fields":2}
…
ki> (world "{'do':'add','journal':'todos','fields':{'title':'Pay the rent','due':'tomorrow','status':'open'}}")
{"entry":"todos:1"}
ki> (world "{'do':'find','journal':'todos','order':'due'}")
{"entry":"todos:1","at":"2026-12-29 08:41","title":"Pay the rent","due":"2026-12-30","status":"open"}
{"found":1,"shown":1}
```

Nothing is ever changed or taken away there: a change is an entry too, and `history` shows them all. The requests are in [the journal](journal.md).

## 4. The panel

```
ki> (service door (door-serve 80))
ok, starting: (services) shows it
ki> (adapter "owner" "*" "*")
its token, shown only now: …
```

Open http://127.0.0.1:8088 and give the token. You see the journals, the services and the sections the assistant adds. The same door is there for programs:

```sh
curl http://127.0.0.1:8088/world -H "Authorization: Bearer TOKEN" -d '{"do":"journals"}'
```

A program that brings something in, mail or a sensor, gets a token of its own that opens only what it needs: `(adapter "imap" "mail" "outbox")`.

## 5. A resident

The agent needs something to think with. One of:

- **a model over the network** that speaks the Messages API: in the panel, name it under *Models* and give its key under *Keys*. What is in the journals then leaves the machine;
- **a model on the machine**: start with `KIOS_MODEL=model.gguf sh run.sh`, then `(service llama (llama-serve 8080 2048))` and `(thinker "local")`. In qemu this is slow, and small models are poor agents: it is for seeing that it works.

```
ki> (service resident (resident))
```

Write to it in the panel under *Talk*: "Remind me on Friday to call Ann". Under its answer stands what it really wrote into the journals, as the journals have it. How it works and how far it may go:
[the resident](resident.md).

## 6. Make it yours

Copy `apps/assistant` to a folder of your own and change who the resident is, what journals it keeps and what it is shown before each work. It is one short file and one page of the panel. Then `APP=../my-agent sh build.sh`.
→ [A program on top](apps.md)

## 7. A real machine

```sh
sh x86/build.sh                 # out/x86/kios.efi
sh x86/live.sh                  # an image of a USB stick, out/x86/kios-live.img, and the owner's token, out/live.token
```

First see whether kios has a driver for your network card: [the list](hardware.md) is short. Write the image to a stick (all that was on it is lost), start the machine from it with Secure Boot off, and read the address
on the screen. Its disks are not touched. From then on you do not need the stick in your hands again:

```sh
python3 tools/ki.py ADDRESS out/live.token file.ki                            # forms, as if typed at its shell
python3 tools/update.py ADDRESS out/live.token out/x86/kios-live.efi          # a new system into the one that runs
```

## When something does not work

| | |
|---|---|
| `there is no ki-check` | it is in the release of Ki, see 1; `KI_CHECK=/path/to/ki-check` names another |
| the build says something is not confirmed | `kic` and `ki-check` are of different versions, or Ki is newer than this kios knows: open an issue with the line |
| `(rejected …)` | `:code` is explained in Ki's SPEC.md; `:line` is that of what you typed |
| `stopped: it had 30 s of the processor` | the limit of a form: `:limit 300 1024` gives it 300 s and 1 GiB |
| a service does not run | `(services)`, then `(service-log NAME)` |
| the resident is silent | `(service-log resident)`; mostly the key or the name of the model |
