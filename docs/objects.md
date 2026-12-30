# Objects: things that have parts, and links to one another

A [journal](journal.md) keeps what happened. A [table](tables.md) keeps rows found by a name. An object is a thing with a number of its own for good: it may hold lists, parts and links to other objects,
and it is found by its number, by what a field says, or by who refers to it. The three have nothing to do with each other, and none is above another: objects have a store of their own.

```
ki> (kind "person" "Who we know." "{'name':'text*','born':'date','boss':'link person','phones':['text*'],'home':{'street':'text','city':'text'}}")
{"kind":"person","fields":7}
ki> (world "{'do':'make','kind':'person','fields':{'name':'anna','phones':['12','13'],'home':{'city':'riga'}}}")
{"object":"person:1","version":1}
ki> (world "{'do':'make','kind':'person','fields':{'name':'boris','boss':'person:1'}}")
{"object":"person:2","version":2}
ki> (world "{'do':'find','kind':'person','where':{'boss.home.city':'riga'}}")
```

The last one is refused: a condition goes into the parts of an object, not over a link. Ask for `person:1` with `deep`, or for who refers to it with `links`.

## Kinds

A kind says which fields its objects have: `{name: "type what it means"}`.

| Type | |
|---|---|
| `int` `money2` `decimal` `time` `date` `text` `symbol` `bool` `data` | as in a table; `*` behind it: with an index (not `decimal` and `data`) |
| `link person`, `link any` | another object, of that kind or of any. It is there: a link to nothing is refused |
| `["text*"]`, `["link person"]` | a list of them |
| `{"street": "text"}`, `[{...}]` | a part with fields of its own; a list of parts |

A kind gets more fields at any time, by the same request; those it has stay. Nothing is rewritten: in the objects that are there the new field is empty.

## Requests

| Request | What it does |
|---|---|
| `kind`: `name`, `about`, `fields` | defines a kind, or gives it more fields |
| `kinds` | all kinds, how many objects each has, their fields |
| `make`: `kind`, `fields` | a new object. Its number is never given again |
| `set`: `object`, `fields` | these fields, also of a part; `null` empties one; a list is given whole |
| `set`: `object`, `plus`, `less` | `plus` adds to a number, or to the end of a list; `less` takes from a list what is equal |
| `if`: a version, in `set` and `drop` | only if the object still has it |
| `drop`: `object` | it goes. Not while another refers to it |
| `all`: `of`, a list of `make`, `set`, `drop` | all of it or nothing. What was made with `"as": "a"` is `@a` in those behind it; two that refer to each other go together |
| `get`: `object`, `deep` | one object; `deep`: so many links far, what it links to is told whole |
| `find`: `kind`, `where`, `order`, `limit`, `after`, `deep` | as in a table. `home.city`: a field of a part. Of a list one that is so is enough |
| `links`: `object` | who refers to it, and by which field |

Objects are for the owner and the [resident](resident.md) alone: an adapter is refused, whatever its lists say.

## In a program

`defkind` (`lib/world/kind.ki`) makes a kind a type of Ki, with functions of its own. What does not fit does not compile:

```
ki> (defkind person "Who we know." (name text*) (born int*) (boss (link person)) (phones (list text)))
ok
ki> (defkind firm "Where they work." (title text*) (chief (link person)))
ok
ki> (try (do (person-kind) (firm-kind) 1) (catch (e ob-bad) 0))
= 1
ki> (try (change-objects s m (let ((a (person-new s m)) (f (firm-new s m))) (do (person-born! s m a 1990) (firm-chief! s m f a) (person-many s m)))) (catch (e ob-bad) 0))
= 1
ki> (try (see-objects s m (person-born s m (firm-chief s m (firm-nth s m 0)))) (catch (e ob-bad) 0))
= 1990
ki> (try (see-objects s m (person-born s m (firm-nth s m 0))) (catch (e ob-bad) 0))
... "type mismatch" :expected person :found firm
```

`(person-kind)` puts the kind into the world; where it is there with fields of other types the first use says so (`ob-bad` 3). `change-objects` is all or nothing: if its body raises `ob-bad`, or something still refers to
what was dropped, nothing was changed. `see-objects` sees one state from beginning to end. All functions of a kind, for numbers, texts, lists and indexes: the head of `kind.ki`. `money2`, `decimal`, `data` and parts are read and
written with requests.

## How it is kept

As the [tables](tables.md#how-it-is-kept), in files `/object/…`: whole in memory, the disk a second behind, nothing written over. A program has a window on the memory where the objects lie, and copies nothing.

In qemu on one machine (x86-64, KVM): in a program that has them open 100 000 objects cost 30 µs each to make in one lot, 1 to 2.6 µs to find one by its number and read a field, 0.7 to 1.5 µs to follow a link; with
the functions of `defkind` some 5 µs for a link and a field. As a request from the shell: 0.5 to 1 ms to read one, 0.8 to 1.8 ms to change one.
