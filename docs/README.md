# Documentation

**Begin here**

1. [First steps](start.md): build it, the shell, the panel, a resident, a real machine. An hour.
2. [How it is put together](architecture.md): what runs where, the way of a request, which file holds what.
3. [A program on top](apps.md): make the machine your agent's.

**Living with it**

- [The journal](journal.md): what is kept, and every request it answers.
- [Tables](tables.md): what is so now, and changes.
- [Objects](objects.md): things with parts and links to one another.
- [The resident](resident.md): how the agent works, what it may do, how it teaches itself.
- [Off and on](power.md): a pause of the whole world.
- [The doors](doors.md): tokens, adapters, files, keys, the shell over the network.
- [The panel](panel.md): the page of the owner, and sections of your own.
- [Services](services.md): programs that keep running, HTTP, code replaced while it serves, the utilities of the shell.
- [A language model on the machine](model.md)
- [The agent in the shell](agent.md): `(agent "a task")`, a model that programs kios from inside.

**The network**

- [Cryptography, TLS and HTTPS](tls.md)
- [A private network (WireGuard)](network.md)
- [Telegram](telegram.md)

**Beneath**

- [The kernel and its shell](kernel.md): processes, memory, the world and its snapshot, the frozen part.
- [On a machine of its own](hardware.md): what hardware, sticks, Wi-Fi, updates, drivers.
- [Build and run](build.md): what a build proves, and what is not there yet.

The language is [Ki](https://github.com/ViruSkin/kilang): its [SPEC.md](https://github.com/ViruSkin/kilang/blob/main/SPEC.md), section 0, is enough to read and write what is here.

In the system itself: `(modules)` lists the library, `(funs "door")` the functions of a module, `(doc "door-serve")` says what one does, `(apropos "journal")` looks for a word.
