# Cryptography, TLS and HTTPS

TLS and HTTPS are those of the library of Ki, in every session: `tls`, `cert`, `pk`, `modn`, `curve`, `aead`, `x25519`, `ed25519`, `sha`,
`http`, `https`. kios adds what lies under them and beside them:

- `tcp.ki`: connections and names made with the files of kios (`/net/tcp`, `/etc/hosts`, DNS), under the names Ki's `net`
  and `dns` have on Linux.
- `fetch.ki`: questions to the web with the answer in an array, `web-get`, `wget`.
- `tlsd.ki`: the other side, a server of TLS 1.3 (docs/services.md, HTTPS).
- `crypto.ki`: what the private network, Telegram and the journal need: SHA-2, HMAC, X25519, ChaCha20-Poly1305, AES.

What is secret does not show in the time: no table is indexed by it, no branch depends on it.

## TLS 1.3

```
ki> (region r (let c (dns-dial "example.com" 443)) (let t (tls-start r c "example.com" (cert-roots r))) (tls-write t "GET / HTTP/1.0\r\n\r\n") …)
```

`tls-start` shakes hands on a connection that is open; then `tls-write`, `tls-read` (0: the server said the end) and
`tls-close`. What goes wrong is raised as `(tls-fail why more)`: `(doc "tls-fail")` says what the numbers are. A
connection that breaks off is an error, not an end; once there are keys nothing counts that is not sealed with them.

The server is checked: its chain of certificates up to a root of trust, their dates, names, purposes and lengths of key,
its signature over the handshake. The roots are Mozilla's (`lib/crypto/roots.pem`, as curl.se gives them): `build.sh` puts them
into `/etc/roots.der`. Not checked: revocation (OCSP, CRL). Servers that have only TLS 1.2 are not reached.

`(net-limit c 30)`: from now on no read of the connection `c` and no write to it waits longer than 30 seconds. Under it
is the file `/net/within` (the connection in the flags, the seconds in the mode).

## HTTPS

```
ki> (web-get "https://api.github.com/zen")
Half measures are as bad as nothing at all.
= 200
```

- `(https-get r url)` gives an `https-answer` in the region `r`: its `status`, `head` and `body`. Redirects are followed,
  10 at most, none from https to http. `https-ask` takes a method, headers, a body and roots of one's own. Both raise
  `(https-fail why more)`.
- `(fetch seconds via method url headers body out res)` asks once and puts the body into the array `out`: the status, or 0
  if there was no answer; `res` 1 the length, 2 whether `out` was too small, 3 why there was no answer. Each line of
  `headers` ends with `\r\n`. `via`, if it is not `""`, is the `A.B.C.D:PORT` the host is reached at.
- `https-open`, `https-head`, then `https-read` or `fetch-part`, and `tls-close`: for an answer that is long, or of which only the beginning is
  wanted (a model, an update).
- `(wget url "/file")`, `(web-get url)`: for the shell.

