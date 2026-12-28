#!/usr/bin/env python3
"""preview_daytab_v1.py (UI, 21 Oct 2026; kanban 6.2; TEST ONLY, cloud): the Day tab as the owner sees it, drawn by the real dayone.js from a
REAL payload saved on the Mac (bench_daytab_v1.py's NEW_*.json, or a text page's JSON), so the layout can be looked at before landing.
A tiny server: /static/<f> from --static, any /api/... answers the payload file (the server's own '_' keys taken from --server-keys so the
header draws), any other path the shell u2.html; then Chromium (Playwright) opens --path and saves a PNG. Nothing on the Mac is touched.
USE: python3 preview_daytab_v1.py --static <dir with u2.html, u2.js, u2chart.js, u2.css, dayone.js, lightweight-charts...> --payload NEW.json
       --server-keys text.json --path '/day/?day=20260715&coin=BTC&m=...' --png out.png [--width 1600 --height 1400] [--click 'text=...']"""
import argparse, http.server, json, os, socketserver, sys, threading


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--static', required=True)
    ap.add_argument('--payload', required=True)
    ap.add_argument('--server-keys', default=None)
    ap.add_argument('--path', required=True)
    ap.add_argument('--png', required=True)
    ap.add_argument('--width', type=int, default=1600)
    ap.add_argument('--height', type=int, default=1500)
    ap.add_argument('--port', type=int, default=8791)
    a = ap.parse_args()
    pay = json.load(open(a.payload))
    if a.server_keys:
        sk = json.load(open(a.server_keys))
        for k, v in sk.items():
            if k.startswith('_') and k not in pay:
                pay[k] = v
    body = json.dumps(pay).encode()
    shell = open(os.path.join(a.static, 'u2.html'), 'rb').read()
    log = []

    class H(http.server.BaseHTTPRequestHandler):
        def _send(self, code, b, ct):
            self.send_response(code); self.send_header('Content-Type', ct); self.send_header('Content-Length', str(len(b)))
            self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            p = self.path.split('?')[0]
            log.append(self.path)
            if p.startswith('/static/'):
                fp = os.path.join(a.static, os.path.basename(p))
                if os.path.isfile(fp):
                    ct = 'text/css' if fp.endswith('.css') else 'text/html' if fp.endswith('.html') else 'application/javascript'
                    return self._send(200, open(fp, 'rb').read(), ct)
                return self._send(404, b'not here', 'text/plain')
            if p.startswith('/api/'):
                return self._send(200, body, 'application/json')
            return self._send(200, shell, 'text/html')

        def log_message(self, *x):
            pass

    srv = socketserver.ThreadingTCPServer(('127.0.0.1', a.port), H)
    th = threading.Thread(target=srv.serve_forever, daemon=True); th.start()
    from playwright.sync_api import sync_playwright
    errs = []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={'width': a.width, 'height': a.height})
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console %s: %s' % (m.type, m.text)) if m.type == 'error' else None)
        pg.goto('http://127.0.0.1:%d%s' % (a.port, a.path), wait_until='networkidle')
        pg.wait_for_timeout(2500)
        pg.screenshot(path=a.png, full_page=True)
        txt = pg.inner_text('body')
        b.close()
    srv.shutdown()
    print('PREVIEW %s: %d requests, %d page errors' % (a.png, len(log), len(errs)), flush=True)
    for e in errs[:10]:
        print('ERROR', e[:300], flush=True)
    print('TEXT (first 1500 chars):', txt[:1500].replace('\n', ' | '), flush=True)
    return 0 if not errs else 1


if __name__ == '__main__':
    sys.exit(main())
