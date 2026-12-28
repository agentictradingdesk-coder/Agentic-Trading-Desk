"""fake_ws_v1 (team/FEED tests, LIVE4): a minimal websocket SERVER on 127.0.0.1 for the receiver's unit tests (RFC 6455 handshake,
unmasked text frames, a ping, a close or a drop). script(conn_index) -> list of actions: ('text', str) | ('ping',) | ('sleep', s) |
('drop',) (socket closed with no close frame) | ('close',). Records the path each client asked for and every pong received."""
import base64, hashlib, socket, struct, threading, time
GUID = b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11'

def _frame(op, payload):
    n = len(payload); h = bytes([0x80 | op])
    if n < 126: h += bytes([n])
    elif n < 65536: h += bytes([126]) + struct.pack('>H', n)
    else: h += bytes([127]) + struct.pack('>Q', n)
    return h + payload

class FakeWS(object):
    def __init__(self, script):
        self.script = script; self.paths = []; self.pongs = 0; self.conns = 0; self.path_of = {}   # conn index -> path asked
        self.srv = socket.socket(); self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); self.srv.bind(('127.0.0.1', 0)); self.srv.listen(8)
        self.port = self.srv.getsockname()[1]; self.base = 'ws://127.0.0.1:%d' % self.port; self.alive = True
        threading.Thread(target=self._accept, daemon=True).start()
    def _accept(self):
        while self.alive:
            try: c, _ = self.srv.accept()
            except OSError: return
            i = self.conns; self.conns += 1
            threading.Thread(target=self._serve, args=(c, i), daemon=True).start()
    def _serve(self, c, i):
        req = b''
        while b'\r\n\r\n' not in req:
            d = c.recv(4096)
            if not d: return
            req += d
        line = req.split(b'\r\n')[0].decode(); self.paths.append(line.split(' ')[1]); self.path_of[i] = line.split(' ')[1]
        key = [l.split(b':', 1)[1].strip() for l in req.split(b'\r\n') if l.lower().startswith(b'sec-websocket-key')][0]
        acc = base64.b64encode(hashlib.sha1(key + GUID).digest())
        c.sendall(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + acc + b'\r\n\r\n')
        c.settimeout(0.05)
        for act in self.script(i):
            if act[0] == 'text': c.sendall(_frame(0x1, act[1].encode()))
            elif act[0] == 'ping': c.sendall(_frame(0x9, b'hi'))
            elif act[0] == 'sleep':
                end = time.time() + act[1]
                while time.time() < end:
                    try:
                        d = c.recv(4096)
                        if d and (d[0] & 0x0f) == 0xA: self.pongs += 1
                    except socket.timeout: pass
                    except OSError: break
            elif act[0] == 'drop': c.close(); return
            elif act[0] == 'close': c.sendall(_frame(0x8, struct.pack('>H', 1000))); time.sleep(0.05); c.close(); return
        while self.alive:                                    # keep the connection open, quiet
            try:
                d = c.recv(4096)
                if not d: return
                if (d[0] & 0x0f) == 0xA: self.pongs += 1
            except socket.timeout: continue
            except OSError: return
    def close(self):
        self.alive = False
        try: self.srv.close()
        except OSError: pass
