"""binance_fake_ws_v1.py (Live/feed V1.7, LIVE4 helper 31 Oct 2026): a scripted Binance websocket SERVER on 127.0.0.1 for FEED-A's replay
(equality_scenario_v1.py) and gap tests, driven step by step by the test. Shaped as tests/hl/hl_fake_ws_v1.py (V1.6), with what a
recorder of many connections needs:
  ws = FaFakeWS(); ws.base                         ws://127.0.0.1:<port> (the recorder's ws_base; plan() adds /stream, /market/stream,
                                                   /market/ws/!forceOrder@arr)
  ws.hold = True / ws.release()                    new connections are held in their HANDSHAKE (the 101 line, then a header line a
                                                   second, never the blank line: the client is inside connect(), no session); release()
                                                   completes every held handshake (each becomes a session)
  ws.by_port(port)                                 the live server side of the client socket whose local port is port (the scenario
                                                   maps a recorder Connection to its session by its socket's port, so A and B of one
                                                   URL are told apart)
  ws.send(c, text) / ws.send_bytes(c, b)           one unmasked text frame on server connection c
  ws.barrier(c)                                    a ping with a fresh payload, then wait for its pong: the recorder routes a chunk's
                                                   frames in order and answers a ping when it reaches it, so every frame sent before
                                                   the ping has been routed
  ws.close_frame(c) / ws.drop(c)                   a close frame (code 1000), then the socket closed / the socket closed with no frame
  ws.conns                                         every server connection in accept order: .path, .port (the client's), .pings, .pongs,
                                                   .closed_by_client, .gone, .held
The server never closes a socket by itself and never answers the client's close frame."""
import base64
import hashlib
import socket
import struct
import threading
import time

_MONO = time.monotonic                                    # bound at import: a scenario may plant time.monotonic later
GUID = b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11'


def frame(op, payload):
    n = len(payload); h = bytes([0x80 | op])
    if n < 126: h += bytes([n])
    elif n < 65536: h += bytes([126]) + struct.pack('>H', n)
    else: h += bytes([127]) + struct.pack('>Q', n)
    return h + payload


class Conn(object):
    def __init__(self, sock, i):
        self.sock = sock; self.i = i; self.buf = b''; self.pongs = []; self.closed_by_client = False; self.texts = []
        self.path = None; self.port = None; self.gone = False; self.held = False; self.live = False; self.accept = b''


class FaFakeWS(object):
    def __init__(self, timeout_s=30.0):
        self.timeout_s = timeout_s; self.conns = []; self.cv = threading.Condition(); self.alive = True; self.seq = 0
        self.hold = False; self.stop_ev = threading.Event(); self.released = threading.Event()
        self.srv = socket.socket(); self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); self.srv.bind(('127.0.0.1', 0)); self.srv.listen(64)
        self.port = self.srv.getsockname()[1]; self.base = 'ws://127.0.0.1:%d' % self.port
        threading.Thread(target=self._accept, daemon=True, name='fa-fake-ws-accept').start()

    def _accept(self):
        while self.alive:
            try: c, peer = self.srv.accept()
            except OSError: return
            with self.cv:
                cn = Conn(c, len(self.conns)); cn.port = peer[1]; self.conns.append(cn)
            threading.Thread(target=self._serve, args=(cn,), daemon=True, name='fa-fake-ws-conn').start()

    def _serve(self, cn):
        c = cn.sock; req = b''
        while b'\r\n\r\n' not in req:
            try: d = c.recv(4096)
            except OSError: d = b''
            if not d:
                with self.cv: cn.gone = True; self.cv.notify_all()
                return
            req += d
        head, _, rest = req.partition(b'\r\n\r\n')
        key = [l.split(b':', 1)[1].strip() for l in head.split(b'\r\n') if l.lower().startswith(b'sec-websocket-key')][0]
        cn.accept = base64.b64encode(hashlib.sha1(key + GUID).digest())
        cn.path = head.split(b'\r\n')[0].split(b' ')[1].decode(); cn.buf = rest
        try:
            if self.hold:
                with self.cv: cn.held = True; self.cv.notify_all()
                c.sendall(b'HTTP/1.1 101 Switching Protocols\r\n')
                while not self.stop_ev.is_set() and cn.held:
                    if self.released.wait(1.0): break
                    c.sendall(b'X-Hold: 1\r\n')
                if self.stop_ev.is_set(): raise OSError('server closed')
                c.sendall(b'Upgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + cn.accept + b'\r\n\r\n')
            else:
                c.sendall(b'HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + cn.accept + b'\r\n\r\n')
        except OSError:
            with self.cv: cn.gone = True; cn.held = False; self.cv.notify_all()
            return
        with self.cv:
            cn.held = False; cn.live = True; self.cv.notify_all()
        while True:
            self._parse(cn)
            try: d = c.recv(65536)
            except OSError: break
            if not d: break
            cn.buf += d
        with self.cv:
            cn.gone = True; cn.live = False; self.cv.notify_all()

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
                if op == 0x1: cn.texts.append(p.decode('utf-8', 'replace'))
                elif op == 0xA: cn.pongs.append(p)
                elif op == 0x8: cn.closed_by_client = True
                self.cv.notify_all()
        cn.buf = b

    def wait(self, cond, what):
        end = _MONO() + self.timeout_s
        with self.cv:
            while not cond():
                left = end - _MONO()
                if left <= 0: raise RuntimeError('fake websocket: timed out waiting for %s' % what)
                self.cv.wait(min(left, 0.1))

    def held_count(self):
        with self.cv:
            return sum(1 for c in self.conns if c.held and not c.gone)

    def release(self):
        """complete every held handshake; new connections are served at once from now on"""
        self.hold = False; self.released.set()
        self.wait(lambda: not any(c.held and not c.gone for c in self.conns), 'the held handshakes to complete')
        self.released.clear()

    def by_port(self, port):
        with self.cv:
            for c in reversed(self.conns):
                if c.port == port and c.live and not c.gone: return c
        return None

    def send(self, c, text):
        self.send_bytes(c, text.encode())

    def send_bytes(self, c, b):
        c.sock.sendall(frame(0x1, b))

    def barrier(self, c):
        self.seq += 1; tag = b'b%d' % self.seq
        c.sock.sendall(frame(0x9, tag))
        self.wait(lambda: tag in c.pongs, 'the pong of barrier %r on connection %d (%s)' % (tag, c.i, c.path))

    def close_frame(self, c):
        c.sock.sendall(frame(0x8, struct.pack('>H', 1000)))
        self.wait(lambda: c.closed_by_client or c.gone, 'the client to answer the close on connection %d' % c.i)
        self.drop(c)

    def drop(self, c):
        try: c.sock.shutdown(socket.SHUT_RDWR)
        except OSError: pass
        try: c.sock.close()
        except OSError: pass
        self.wait(lambda: c.gone, 'connection %d to end' % c.i)

    def close(self):
        self.alive = False; self.stop_ev.set(); self.released.set()
        try: self.srv.close()
        except OSError: pass
        for cn in list(self.conns):
            try: cn.sock.close()
            except OSError: pass
