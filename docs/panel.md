# The panel

The owner opens `/` of the machine and gives the token once (`(adapter "owner" "*" "*")` at the console makes one). The page is one file, `door.html`, with no
library and nothing loaded from elsewhere. It is a frame: a list of sections on the left, one of them on the right. kios brings Talk, Drafts, All journals, Search
and, under System, Overview, Services, Resident, Models, Keys, Who may come in, Network. The rest comes from two places.

## Sections of a program

A file named in `pages` of [app.json](apps.md) is run by the panel after the owner has come in:

```js
kios.page({name: 'plants', title: 'Plants', group: 'Greenhouse', order: 10, async show(me, ...args) {
  const l = await rows({do: 'find', journal: 'plants', order: 'name', limit: 200});
  if (me != turn) return;                       // the owner went on to another section meanwhile
  main.append(l.length ? table(l, ['name', 'watered']) : none());
}});
kios.group('Greenhouse');                       // a heading of the menu, in the order they are named
kios.words({Talk: 'Gespräch', Search: 'Suche'}); // the panel in another language: its own words and yours, those left out stay English
```

- `name` (the address is `#name/arg/arg`), `title`, `group` (none: at the top), `order`. `of: 'plants'` instead of a place in the menu makes a page that belongs to that section
  (one plant); its heading is its first argument.
- A page of the name of another takes its place, so a program can replace a section of kios.
- `await ask(request)` sends a request to `/world` ([journal.md](journal.md)) and gives the lines of the answer; `rows` only the entries. `add(journal, fields)`, `change(entry, fields)`.
  `sys({do: 'services'})` asks about the machine.
- `$('div', {className: 'r'}, ...children)` makes an element. Text goes in as text, never as HTML: what is in the journals was partly written by strangers. `card(entry)`, `table(rows, fields)`,
  `tile(words, value, section)`, `link(entry, words)`, `none(words)`, `go(name, ...args)`, `fail(error)`, `T(words)`.

## Sections of the resident

The resident (or the owner) adds one with an entry of the journal `pages`, without a new build:

```json
{"do":"add","journal":"pages","fields":{"name":"dry","title":"Dry plants",
 "show":"Not watered this month {\"do\":\"find\",\"journal\":\"plants\",\"where\":{\"watered\":{\"to\":\"2026-11-30\"}}}","fields":"name watered"}}
```

`show` has a line for each part, a heading and a request; `fields` are the columns (none: whole entries). `off` takes the section away. Nothing of it is run: only the requests `find`,
`agenda`, `total` and `search` are done, so a page cannot do more than show.
