# A language model on the machine itself

`KIOS_MODEL` names a GGUF file, and `llama.ki`, a module of the library, answers with it:

```sh
KIOS_MODEL=SmolLM2-135M-Instruct-Q8_0.gguf sh run.sh
```
```
model: /model/SmolLM2-135M-Instruct-Q8_0.gguf, 138 MiB, in place
ki> (llama "What is the capital of France?")
The capital of France is Paris. Paris is a city located in the northern part of the country, ...
= 20
ki> (service llama (llama-serve 8080 2048))
ok, starting: (services) shows it
```

The service has the API of OpenAI at http://127.0.0.1:8089/v1 (`POST /v1/chat/completions`, streamed or whole, `GET
/v1/models`, `/health`), and at http://127.0.0.1:8089/ a page to chat with the model. 2048 is the length of the cache, the
longest conversation in tokens; a chat that goes on runs only its new tokens. It takes one connection at a time; others wait.
Being a service, it starts again with the machine, as long as `KIOS_MODEL` is given. `(llama q)` writes for 20 s at
most; `(llama-for q n ms temp)` says how long.

The weights are in memory once. qemu puts the file at 0x100000000 (`run.sh` makes the machine that much larger), the kernel
locks it with the PMP, read only, and keeps it as the frozen file `/model/NAME`. A program that maps it (`map-file` of Ki:
`fstat`, `mmap`) gets the pages of the file themselves in its page table, read only, 64 at a time as it touches them: no frame
is taken, nothing is copied, and they do not count against its `:limit`. A page the program writes to becomes a copy of its
own. The engine multiplies the blocks of Q4_0, Q4_1 and Q8_0 as they lie in the file (`dot` of Ki 0.19); weights of other
types are turned into Q8_0 or f32 in the memory of the program. A process maps one such file at a time; the bytes of any other
file are copied when it is mapped.

On x86-64 models are kept on the disk (its last quarter) and stay there from one start to the next:

```
ki> (model-get "http://10.0.2.2:8000/small.gguf")        ; into memory, then to the disk
ki> (models)
* small.gguf  138 MiB
255 MiB of the disk are free for more; * is in memory
ki> (model "other")                                      ; that one into memory; the machine starts with it from now on
ki> (model-rm "small")
```

The quarter is divided into places of up to 8 GiB, two at least. A model larger than a place takes several, one after another, so it may be as long as the quarter; it has to fit in memory whole (memory that programs have not taken: a model gets it when it comes, and programs have it again when it goes),
with the programs that use it.

The engine is `model.ki`, the file of the project killm as it is there; `llama.ki` is the rest: opening the model, the shell's
`llama`, the server. It knows the kinds Llama, Qwen2 and Qwen3 (with experts too), DeepSeek 2 and Qwen4
(`qwen4exp`; not run on kios yet). Both use the modules `float`, `buf`, `bytes`, `fmt`, `map`, `vec` and `json` of Ki's own library, which
`build.sh` takes from there, so programs of the session have them too. In qemu, which translates RISC-V instructions one by
one, the 135M model makes about 2 tokens a second, and reads a prompt at the same speed.
