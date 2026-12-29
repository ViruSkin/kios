# A private network (WireGuard)

kios can be a machine of a private network by itself. The owner gives the service `net` a file of `wg-quick`, once:

```
(service net (net-serve))              on kios; it waits for the file
curl https://KIOS/key -H "Authorization: Bearer TOKEN" --data @conf.json      {"host":"net/conf","key":"[Interface]\nPrivateKey = …"}
```

Of the file it reads `PrivateKey` and `Address` of `[Interface]`, and `PublicKey`, `AllowedIPs` and `Endpoint` of each `[Peer]`; it is kept as `/key/net/conf`, which only the service
`net` can read. From then on a program reaches the machines of the network as any other, by address, or by name if `/etc/hosts` has it, and the services of kios are
reached at its address there: the same doors, the same tokens.

- `wg.ki` is WireGuard itself: BLAKE2s, the handshake from both sides, sessions renewed after 2 minutes, nothing taken twice. No input or output in it.
- `net.ki` carries the packets. To a machine with an address outside they go by UDP; if it does not answer there and the network has a relay (a WebSocket by TLS), through that:
  the relay sees only what is encrypted.
- `/net/vpn/A.B.C.D/BITS` of the kernel is all it asks for: the one program that has it open is given the packets that go to that network, the
  datagrams that come to port 51820, word that the relay said something, and a tick each second, one thing at each read; what it writes comes in as
  if received. The kernel takes a packet from an address of the network by this way only, and the service only from the machine whose address it is.
- Not here: preshared keys, cookies (what a machine under attack answers with), IPv6, a way out to the internet through another machine.

**A network with a coordinator** (one that says who is there now) is for a program on top ([apps.md](apps.md)): its service, also named `net`, keeps `/etc/net.peers` as the coordinator
says (a line `P PUBLIC-KEY ADDRESS[/BITS] ENDPOINT` a machine, `-` for one with none; `R ADDRESS` for the relay; `E` at the end), writes its own key and address
to `/key/net/me`, and runs `net-carry` beside it. The packets are carried by the same code.
