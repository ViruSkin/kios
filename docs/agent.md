# The agent in the shell

`(agent "a task")` gives the task to Claude, with two tools: `ki`, a Ki form done in the session as the shell does
it, and `spec`, a section of Ki's SPEC.md. Section 0, the quick reference, is in the system prompt, after a few
lines on how kios differs from it (`build.sh` puts SPEC.md into the session as `spec-text`). Claude writes definitions and expressions, sees what came of them — `ok`, the reports of `kic`, the output and
the value, `aborted` — fixes what is wrong and goes on, until it answers in words. What it defines stays in the
session, for the user and for later tasks. Each step is shown:

```
ki> (agent "Define twice, then compute twice 21.")
Step 1.
» (defn twice :in ((x u64)) :out (r u64) :eff () :body (* 2 true))
(rejected
  :diags ((diag
            :code E-TYPE-MISMATCH
            …
Step 2.
» (defn twice :in ((x u64)) :out (r u64) :eff () :body (* 2 x))
ok
Step 3.
» (twice 21)
= 42
twice 21 is 42. Done ✔
= 4
ki> (twice 5)
= 10
```

(The first step has a mistake on purpose.) The agent is Ki too, in `agent.ki`: the conversation is kept as JSON and sent whole each turn, the replies
as they came (thinking blocks included); the system prompt tells Claude where it is and the Ki it needs.

The tool is the file `/ki`, for any program: write a form to it, read what came of it. The kernel starts a job for
the form as for one typed in the shell, keeps its output instead of showing it, and gives it to the reader
(`ki-run` and `ki` in `lib.ki`). `(forget "NAME")` written there is `:forget NAME`, so the agent can take its own
definitions out of the world too (and is told what uses one it may not take).

### Other models

`(agent-run PORT "MODEL" "task")` is the same with another model that speaks the Messages API, behind a gateway:
`tools/proxy.py --upstream URL` sends every request there, and the key in `ANTHROPIC_API_KEY` goes with it as `x-api-key`.
Run on real models through such a gateway (2026-12-18), before SPEC.md was given to them:

- `deepseek-flash`: "Define fib (iterative, u64), compute fib 30, check fib 90": 3 turns, 832040 and 2880067194370816120.
- `glm-5.2`: "Count the primes below 100000 with a sieve in an array, print the first 10": 12 turns, through mistakes
  that kic reported and a wrong count it saw in its own output; 9592 and `2 3 5 7 11 13 17 19 23 29`.

With section 0 in the prompt, the sieve took `glm-5.2` 15 turns (the count right in the second, then its own way of
printing numbers, and unbalanced parentheses) and `deepseek-flash` 7. Neither asked for another section.

## Claude, through a proxy

A key of the API should not enter kios, so it reaches the API through `tools/proxy.py` on the machine qemu runs on: kios
sends plain HTTP to
10.0.2.2:8080, the proxy sends it on over HTTPS and gives the reply back. It reaches only the hosts allowed
(`api.anthropic.com` unless `--allow` says more), listens on 127.0.0.1 only, and adds the key itself
(`ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, or the sign-in of `ant auth login`): the key never enters kios.

The library of every session — `sys.ki` (the system calls), `lib.ki`, `crypto.ki`, `util.ki`, `web.ki`, `tcp.ki`, `fetch.ki`, `tlsd.ki`, TLS and HTTPS of Ki, the modules of Ki's own library that a program needs most (`float`, `text`, `list`, `strs`, `dict`, `nums`, `own-list`, `vec`, `map`, `json` and others; a list or a table takes a closure: `(list-each l (fn (x) …))`), `model.ki`, `llama.ki`, SPEC.md of Ki as a
string and `agent.ki` — is compiled once by `build.sh` (`kic riscv64 out/lib.ki out/lib.kil lib`). qemu loads it at
0xC2800000, the kernel keeps it as the file `/lib.kil`, and `kic` checks and compiles each form against it (`with
/lib.kil`): it reads only the heads of the library's functions, and of them compiles only those the form needs (a
word of the form, or of a head it needs), and puts the form's code after the library's, so a form takes 0.3 to 0.4 s
(0.7 s with every head, 2.1 s when the whole library was compiled with each). Most of the rest is kic touching some
12 MiB of memory: the kernel gives it frames made zero beforehand, while the processor would sleep (`clean-some`). `lib.ki`'s `ask` sends a question to the
Messages API (`claude-opus-5-5`) through the proxy and prints the text of the answer:

```sh
ANTHROPIC_API_KEY=... python3 tools/proxy.py     # in one terminal
sh run.sh                                  # in another
```
```
ki> (ask "In one sentence: what is a page table?")
A page table is …
= 200
```

The result is the HTTP status (anything but 200: the reply is printed as it came).

qemu puts `out/kic` into memory at 0xC2000000 (`-device loader`); the kernel takes it as the file `/bin/kic`.
