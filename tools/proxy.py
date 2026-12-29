"""proxy.py: plain HTTP from kios, HTTPS to the world.

For questions to Claude with a key that is not to enter kios. A program in kios connects to this proxy (10.0.2.2:8080 seen from qemu's own network,
127.0.0.1:8080 here) and sends an ordinary HTTP/1.1 request with the Host it means; the proxy sends it on over HTTPS
to that host and gives back the reply (whole, with Content-Length, then closes).

- Only the hosts allowed are reached (api.anthropic.com unless --allow says more); others get 403.
- The credential stays on this machine: for api.anthropic.com the proxy adds x-api-key from ANTHROPIC_API_KEY (or
  Authorization: Bearer from ANTHROPIC_AUTH_TOKEN, or from `ant auth print-credentials --access-token` after
  `ant auth login`) when the request has none. kios never holds it.
- It listens on 127.0.0.1 only.

    python3 tools/proxy.py                       # port 8080
    python3 tools/proxy.py --port 8081 --allow api.anthropic.com --allow example.com
    python3 tools/proxy.py --upstream http://127.0.0.1:9000     # (tests) every request goes there instead
    ANTHROPIC_API_KEY=... python3 tools/proxy.py --upstream https://gateway/anthropic   # a gateway that speaks the Messages API
"""
import argparse, http.server, os, shutil, subprocess, sys, time, urllib.error, urllib.request

HOP = {'host', 'connection', 'content-length', 'accept-encoding', 'proxy-connection', 'proxy-authorization',
       'keep-alive', 'transfer-encoding', 'te', 'trailer', 'upgrade'}


def make_handler(allow, upstream):
    class Handler(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'

        def reply(self, status, body, ctype='text/plain; charset=utf-8'):
            self.send_response(status)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(body)
            self.close_connection = True

        def forward(self):
            t0 = time.time()
            host = (self.headers.get('Host') or '').split(':')[0].lower()
            n = int(self.headers.get('Content-Length') or 0)
            body = self.rfile.read(n) if n else None
            if host not in allow:
                self.reply(403, b'proxy.py: host not allowed: %s\n' % host.encode())
                self.log('%s %s%s -> 403 (not allowed)' % (self.command, host, self.path))
                return
            url = (upstream or 'https://' + host) + self.path
            req = urllib.request.Request(url, data=body, method=self.command)
            for k, v in self.headers.items():
                if k.lower() not in HOP:
                    req.add_header(k, v)
            req.add_header('Accept-Encoding', 'identity')
            have = {k.lower() for k in self.headers.keys()}
            if host == 'api.anthropic.com' and not ({'x-api-key', 'authorization'} & have):
                if os.environ.get('ANTHROPIC_API_KEY'):
                    req.add_header('x-api-key', os.environ['ANTHROPIC_API_KEY'])
                elif os.environ.get('ANTHROPIC_AUTH_TOKEN'):
                    req.add_header('Authorization', 'Bearer ' + os.environ['ANTHROPIC_AUTH_TOKEN'])
                elif shutil.which('ant'):
                    # signed in with `ant auth login`: a short-lived token, taken anew for each request, never kept
                    tok = subprocess.run(['ant', 'auth', 'print-credentials', '--access-token'], capture_output=True, text=True).stdout.strip()
                    if tok:
                        req.add_header('Authorization', 'Bearer ' + tok)
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    status, ctype, data = r.status, r.headers.get('Content-Type', 'application/octet-stream'), r.read()
            except urllib.error.HTTPError as e:
                status, ctype, data = e.code, e.headers.get('Content-Type', 'text/plain'), e.read()
            except Exception as e:  # no connection, TLS, timeout
                status, ctype, data = 502, 'text/plain; charset=utf-8', ('proxy.py: %s\n' % e).encode()
            self.reply(status, data, ctype)
            self.log('%s %s%s -> %d, %d bytes, %.1f s' % (self.command, host, self.path, status, len(data), time.time() - t0))

        do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = forward

        def log(self, msg):
            sys.stderr.write('proxy.py: %s\n' % msg)
            sys.stderr.flush()

        def log_message(self, *a):
            pass

    return Handler


def main():
    ap = argparse.ArgumentParser(description='Plain HTTP from kios, HTTPS to the hosts allowed.')
    ap.add_argument('--port', type=int, default=8080, help='0: any free port (printed on the first line)')
    ap.add_argument('--allow', action='append', default=[], help='a host it may reach (api.anthropic.com if none)')
    ap.add_argument('--upstream', help='send every request here instead (a gateway that speaks the Messages API, or a test server)')
    a = ap.parse_args()
    allow = {h.lower() for h in (a.allow or ['api.anthropic.com'])}
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', a.port), make_handler(allow, a.upstream))
    print(srv.server_address[1], flush=True)
    sys.stderr.write('proxy.py: 127.0.0.1:%d (10.0.2.2:%d from kios), hosts: %s\n' % (srv.server_address[1], srv.server_address[1], ', '.join(sorted(allow))))
    srv.serve_forever()


if __name__ == '__main__':
    main()
