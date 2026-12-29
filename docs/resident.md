# The resident

`(world-new)` makes the journals the resident itself needs (settings, inbox, outbox, handled, triggers, tasks, drafts, spaces, skills, notes, pages), and
`(service resident (resident))` the one who lives there. It sleeps until there is work: a message in `inbox`, a new entry a trigger
waits for (`triggers`: a journal, words, what to do then), a task whose time has come (`tasks`). It is told the journals, its notes and what was said last in that space, and works with the
requests of [journal.md](journal.md); its answer goes to `outbox`. What it wrote bears its name and its cause.

- An answer has the field `wrote`: the entries that were written for it, as the journal has them. A model may say "noted" and have
  written nothing; the page shows what is so under each answer.
- What it has done is a journal too (`handled`): after the power went it goes on where it was, answers nothing twice, and
  gives up what it began three times and never ended.
- How far a work may go does not hang on what the model makes of a text. In a work about something from outside it may add an entry
  (marked outside) or a draft, but no task, note, trigger or skill, and change nothing. If the owner speaks and the model looks at
  such an entry, it may do all but triggers, spaces and skills. Of what came from outside, the first message of any other work has
  only the names.
- If the model does not answer, it tries again after 30 s, then ever later up to 10 minutes, or as soon as something is written; the
  owner is told once. A request the model refuses three times is given up.
- It cannot write to `inbox`, `outbox`, `handled`, `settings` or `adapters`. To other people it writes only `drafts`: the owner sends them.
- Who it is, what it knows of the world and how it speaks is not in the system but in the journal `settings`, one entry a setting, the last one counts:
  `persona` (added to what every resident is told), `look` (lines `HEADING {request}`: what they answer is shown to it before each work),
  `say-stuck`, `say-refused`, `say-away`, `say-key`, `say-again` (what the owner is told when a work cannot be done). A program on top writes them
  ([apps.md](apps.md)); the owner changes them in the panel.
- It may make pages of the panel (the journal `pages`, [panel.md](panel.md)).
- It teaches itself. Asked by the owner, it writes a skill: a function of text to text in Ki, with the request `{"do":"skill","name":…,
  "about":…,"code":"(defn …)","try":…}`. `kic` checks it (with its effects, `(div heap (err oom))`, no file, journal or network can be
  reached), it is run on the text of `try` as a program of its own, and kept in the journal `skills` if it came to an end.
  `{"do":"use","name":…,"text":…}` uses it. The skill `before` adds its text to each work, `after` gets each answer and gives the one
  that is said: so it changes itself while it runs. A skill that fails later is marked so, and the one before it is used again at once.
- `(service resident (live-serve "resident-step"))` instead lets its own code be replaced while it lives: define `resident-step` in the
  session, then `(live "resident-step")` ([services.md](services.md)).
- `(thinker "local")` thinks with the model of the machine; `(thinker "NAME URL")` with one that speaks the Messages API at that URL
  (with the key of `POST /key`), `(thinker "NAME URL A.B.C.D:PORT")` reaches the host of the URL by way of that address: the TLS is
  still with the host. `GATE="HOST=ADDRESS:PORT" python3 x86/serve.py …` is such a way, on a machine that sees the host. With a
  model that is not on this machine, what is in the journals leaves it.
