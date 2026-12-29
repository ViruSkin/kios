#!/usr/bin/env python3
"""telegram.tl of the schemas Telegram publishes (https://core.telegram.org/schema/json and /schema/mtproto-json): what tl.ki reads and writes by.
  python3 tools/tl.py API.json MTPROTO.json LAYER > lib/telegram/telegram.tl
A line: the number of a constructor or a method (8 hexadecimal digits), its name, its fields NAME:TYPE. Types: i int, l long, d double, s string, b bytes, q int128,
Q int256, B Bool, o a value that says itself what it is, V and a type (Vector), v and a type (vector, without its number), # flags; N.BIT? before a type: there only if that bit of the
Nth flags field is set; t: only that bit. All constructors are here, so that whatever comes can be read. Of the methods only those below: what is not in the table cannot be asked for,
and nothing here writes to anybody or changes anything in the account but its own session."""
import json, re, sys
METHODS = """ping_delay_disconnect invokeWithLayer initConnection auth.sendCode auth.signIn auth.checkPassword auth.logOut
account.getPassword users.getUsers updates.getState messages.getDialogs messages.getHistory""".split()
B = {'int': 'i', 'long': 'l', 'double': 'd', 'string': 's', 'bytes': 'b', 'int128': 'q', 'int256': 'Q', 'Bool': 'B', '#': '#', 'true': 't'}
def kind(t, flags):
    m = re.match(r'(flags\d*)\.(\d+)\?(.*)', t)
    if m: return '%d.%s?%s' % (flags.index(m[1]) + 1, m[2], kind(m[3], flags))
    m = re.match(r'([Vv])ector<(.*)>$', t)
    if m: return m[1] + kind(m[2].lstrip('%'), flags)
    return B.get(t, 'o')
def line(c, name):
    flags = [p['name'] for p in c['params'] if p['type'] == '#']
    return ' '.join(['%08x' % (int(c['id']) & 0xffffffff), name] + [p['name'] + ':' + kind(p['type'], flags) for p in c['params']])
api, mt = (json.load(open(f)) for f in sys.argv[1:3])
skip = {'vector', 'true', 'boolTrue', 'boolFalse', 'null'}
print('00000000 layer%s' % sys.argv[3])
for c in [c for c in mt['constructors'] if c['predicate'] == 'rpc_error'] + api['constructors']:       # the rest of MTProto itself is in mtproto.ki
    if c['predicate'] not in skip: print(line(c, c['predicate']))
seen = set()
for d in (mt, api):
    for m in d['methods']:
        if m['method'] in METHODS: seen.add(m['method']); print(line(m, m['method']))
if set(METHODS) - seen: sys.exit('not in the schema: ' + ' '.join(set(METHODS) - seen))
