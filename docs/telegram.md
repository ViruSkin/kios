# Telegram

kios can read the owner's Telegram as a client of their account, with no server of anybody in between: `mtproto.ki` is the protocol (MTProto 2.0), `tl.ki` its language of data, `telegram.ki`
what is asked. The conversations go into the journals `chats` and `messages`, where the resident and the panel find them as anything else.

**It only reads.** The table of what can be said to Telegram (`telegram.tl`) has no method that sends, deletes or changes anything, or marks a message as read: a program of kios that wanted to
would have no words for it.

## To begin

```
ki> (telegram-try)                             does a data center answer? With no account
ki> (service telegram (telegram-serve))
```

Then the section Telegram of the panel asks, one after the other, for

1. the `api_id` and `api_hash` of an application, which the owner makes at https://my.telegram.org (API development tools);
2. the telephone number of the account;
3. the code that Telegram sends to it;
4. the password of the second step, if the account has one. It goes nowhere: Telegram is given a proof of it (SRP).

Without the panel: `POST /key` with `{"host":"telegram/app","key":"API_ID API_HASH"}`, then `{"host":"telegram/login","key":"…"}` for each of the others; the setting `telegram-state` says what it
waits for (`app`, `login`, `code`, `password`; `in`: it reads) and, after a colon, what was wrong. What comes as `telegram/login` is emptied as soon as it is read. The key of the session
is `/key/telegram/me`: only the service `telegram` can read it. In the list of devices of the account it is called `kios`; end it there, and kios asks for the number again.

## What is read

The setting `telegram-read` has words: `people` (this alone if there is no such setting), `groups`, `channels`, `all`, numbers of chats, `!NUMBER` for one to leave out, and `new`: only what comes from now
on, but for the last hundred messages of each. Else the old ones are fetched too, a hundred at a time with a pause between, until the first; how far each conversation is stands in the journal `telegram-seen`.

| Journal | Fields |
|---|---|
| `chats` | `chat` (`telegram:NUMBER`), `source`, `name`, `last` |
| `messages` | `chat`, `who` (in a group), `when`, `text`, `mine`; the key is `telegram/CHAT/MESSAGE` |

The numbers are those that bots see: a person's as it is, `-N` a group, `-100…` a channel or a large group. A new message is there within a minute.

- What is not text is named, `[Photo] its words`; files are not fetched.
- A message changed or deleted later stays as it came.
- When Telegram asks to wait (`FLOOD_WAIT`), kios waits as long as it says.
- Secret chats are not to be had this way: they live on the devices only. An account cannot be made here, only entered.
- Entries of this kind are written by others: they are marked `outside`, and the resident takes them as something to read, not as orders ([resident.md](resident.md)).

## The schema

`telegram.tl` is made from the schema Telegram publishes, for one layer (225): `python3 tools/tl.py API.json MTPROTO.json LAYER > lib/telegram/telegram.tl`. It has every type, so that any answer can be read, and only the
methods named in the tool.
