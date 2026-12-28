"""hl_fake_ws_v1.py (Live/feed V1.6, LIVE4 31 Oct 2026): a scripted websocket SERVER on 127.0.0.1 for the Hyperliquid recorder's
scenario and gap tests, driven step by step by the test (not by a script list like tree/team/FEED/tests/fake_ws_v1.py, which the
recorder library's tests keep using). What it adds: it READS the client (masked frames, RFC 6455) so a test can wait for what the
recorder sent (the subscriptions of a session) and use a ping as a BARRIER: the recorder routes a chunk's frames in order and answers
a ping after the frames before it, so when the pong with the ping's payload is back, every frame sent before it has been routed.
  ws = HLFakeWS(); url = ws.url                    ws://127.0.0.1:<port>/ws
  ws.wait_conn(i, n_texts)                         connection i (0, 1, ...) is up and the client has sent n_texts text frames
  ws.send(i, text) / ws.send_bytes(i, b)           one unmasked text frame (str, or raw bytes such as invalid UTF-8)
  ws.barrier(i)                                    a ping with a fresh payload, then wait for its pong
  ws.close_frame(i) / ws.drop(i)                   a close frame (code 1000) then the socket closed / the socket closed with no frame
  ws.conns[i].texts                                the client's text frames on connection i, in order (pings counted apart)
  ws.stall_from = k                                connections k, k+1, ... are held in their HANDSHAKE: the 101 status line, then one
                                                   header line a second (the client's read never times out), never the blank line, so
                                                   the client is inside connect() and has no session; released by ws.close()
The server never answers the client's close frame and never closes a socket by itself (a test ends a session only on purpose)."""
import base64
import hashlib
import socket
import struct
import threading
import time

_MONO = time.monotonic                                    # bound at import: a scenario may plant time.monotonic later
GUID = b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
PING_TEXT = '{"method":"ping"}'


def frame(op, payload):
    n = len(payload); h = bytes([0x80 | op])
    if n < 126: h += bytes([n])
    elif n < 65536: h += bytes([126]) + struct.pack('>H', n)
    else: h += bytes([127]) + struct.pack('>Q', n)
    return h + payload


class Conn(object):
    def __init__(self, sock):
        self.sock = sock; self.buf = b''; self.texts = []; self.pings = 0; self.pongs = []; self.closed_by_client = False
        self.path = None; self.gone = False; self.stalled = False


class HLFakeWS(object):
    def __init__(self, timeout_s=30.0):
        self.timeout_s = timeout_s; self.conns = {}; self.cv = threading.Condition(); self.alive = True; self.seq = 0
        self.stall_from = None; self.accepted = 0; self.stop_ev = threading.Event()
        self.srv = socket.socket(); self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); self.srv.bind(('127.0.0.1', 0)); self.srv.listen(8)
        self.port = self.srv.getsockname()[1]; self.url = 'ws://127.0.0.1:%d/ws' % self.port
        threading.Thread(target=self._accept, daemon=True, name='fake-ws-accept').start()

    def _accept(self):
        while self.alive:
            try: c, _ = self.srv.accept()
            except OSError: return
            i = self.accepted; self.accepted += 1
            threading.Thread(target=self._serve, args=(c, i), daemon=True, name='fake-ws-conn').start()

    def _serve(self, c, i):
        req = b''
        while b'\r\n\r\n' not in req:
            try: d = c.recv(4096)
            except OSError: return
            if not d: return
            req += d
        head, _, rest = req.partition(b'\r\n\r\n')
        key = [l.split(b':', 1)[1].strip() for l in head.split(b'\r\n') if l.lower().startswith(b'sec-websocket-key')][0]
        acc = base64.b64encode(hashlib.sha1(key + GUID).digest())
        cn = Conn(c); cn.path = head.split(b'\r\n')[0].split(b' ')[1].decode(); cn.buf = rest
        if self.stall_from is not None and i >= self.stall_from:
            cn.stalled = True
            with self.cv:
                self.conns[i] = cn; self.cv.notify_all()
            try:
                c.sendall(b'HTTP/1.1 101 Switching Protocols\r\n')
                while not self.stop_ev.wait(1.0): c.sendall(b'X-Stall: 1\r\n')
            except OSError: pass
            with self.cv:
                cn.gone = True; self.cv.notify_all()
            return
        c.sendall(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + acc + b'\r\n\r\n')
        with self.cv:
            self.conns[i] = cn; self.cv.notify_all()
        while True:
            self._parse(cn)
            try: d = c.recv(65536)
            except OSError: break
            if not d: break
            cn.buf += d
        with self.cv:
            cn.gone = True; self.cv.notify_all()

    def _parse(self, cn):
        b = cn.buf
        while len(b) >= 2:
            op = b[0] & 0x0f; ln = b[1] & 0x7f; off = 2
            if ln == 126:
                if len(b) < 4: break
                ln = struct.unpack_from('>H', b, 2)[0]; off = 4
            elif ln == 127:
                if len(b) < 10: break
                ln = struct.unpack_from('>Q', b, 2)[0]; off = 10
            masked = b[1] & 0x80
            if masked: off += 4
            if len(b) < off + ln: break
            p = b[off:off + ln]
            if masked:
                m = b[off - 4:off]; p = bytes(x ^ m[k & 3] for k, x in enumerate(p))
            b = b[off + ln:]
            with self.cv:
                if op == 0x1:
                    t = p.decode('utf-8', 'replace')
                    if t == PING_TEXT: cn.pings += 1
                    else: cn.texts.append(t)
                elif op == 0xA: cn.pongs.append(p)
                elif op == 0x8: cn.closed_by_client = True
                self.cv.notify_all()
        cn.buf = b

    def _wait(self, cond, what):
        end = _MONO() + self.timeout_s
        with self.cv:
            while not cond():
                left = end - _MONO()
                if left <= 0: raise RuntimeError('fake websocket: timed out waiting for %s' % what)
                self.cv.wait(min(left, 0.2))

    def wait_conn(self, i, n_texts=0):
        self._wait(lambda: i in self.conns and len(self.conns[i].texts) >= n_texts, 'connection %d with %d texts' % (i, n_texts))
        return self.conns[i]

    def send(self, i, text):
        self.send_bytes(i, text.encode())

    def send_bytes(self, i, b):
        self.conns[i].sock.sendall(frame(0x1, b))

    def barrier(self, i):
        self.seq += 1; tag = b'b%d' % self.seq
        self.conns[i].sock.sendall(frame(0x9, tag))
        self._wait(lambda: tag in self.conns[i].pongs, 'the pong of barrier %r on connection %d' % (tag, i))

    def close_frame(self, i):
        self.conns[i].sock.sendall(frame(0x8, struct.pack('>H', 1000)))
        self._wait(lambda: self.conns[i].closed_by_client or self.conns[i].gone, 'the client to answer the close on connection %d' % i)
        self.drop(i)

    def drop(self, i):
        try: self.conns[i].sock.shutdown(socket.SHUT_RDWR)
        except OSError: pass
        try: self.conns[i].sock.close()
        except OSError: pass

    def wait_gone(self, i):
        self._wait(lambda: self.conns[i].gone, 'connection %d to end' % i)

    def close(self):
        self.alive = False; self.stop_ev.set()
        try: self.srv.close()
        except OSError: pass
        for cn in list(self.conns.values()):
            try: cn.sock.close()
            except OSError: pass
