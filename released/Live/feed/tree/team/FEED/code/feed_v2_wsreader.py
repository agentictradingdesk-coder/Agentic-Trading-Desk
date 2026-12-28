#!/usr/bin/env python3
"""wsreader.py -- a BULK websocket client for the feed's readers (engine2_20260911 session 4, the RED-feed fix; PAPER F258).

Why (out/RED_20260911.md): the stock client (websocket-client, `recv_data`) costs THREE socket reads per frame -- a 2-byte
header, the length bytes, the payload -- and every read releases and re-takes the interpreter lock (the GIL). With the parser,
the writer and the spool running in the same process, each re-take can wait a whole switch interval (5 ms by default), so one
reader thread drains a few hundred frames per second at most while the process shows 20-40 % CPU: the kernel buffer fills, the
exchange's send buffer fills, the exchange closes the socket ("Connection to remote host was lost"), and the lag climbs to
seconds. This client does ONE read per chunk (up to RECV_BYTES) and decodes every complete frame from the chunk in pure Python:
one GIL round trip per chunk of ~50-300 frames instead of three per frame. Frames are yielded in wire order; nothing is
re-ordered; every frame carries the receive stamp of the chunk that completed it (time.time_ns() taken right after the read).

What it does: the HTTP upgrade handshake (RFC 6455 §4), TLS via the standard library (certifi's bundle when importable, as
websocket-client does), the frame decoder for SERVER frames (unmasked; continuation frames re-assembled), control frames
(ping -> a pong is sent back with the same payload; pong counted; close -> ConnectionError), client frames masked as the
RFC requires. It does NOT: proxies, extensions, compression (Binance sends none), client-side fragmentation.

Backlog visibility (the health row's `recv_backlog`): `backlog_bytes()` = bytes waiting in the kernel socket buffer (FIONREAD)
plus the TLS layer's decrypted-but-unread bytes (`SSLSocket.pending()`), read by the health ticker at any time."""
import base64, errno, hashlib, os, select, socket, ssl, struct, time
import fcntl, termios

RECV_BYTES = 1 << 18                 # one read takes up to 256 KB (a TLS read returns at most one record, 16 KB, per call)
RCVBUF_BYTES = 4 << 20               # asked of the kernel before connect (macOS caps at kern.ipc.maxsockbuf; the smaller wins)
GUID = b'258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
OP_CONT, OP_TEXT, OP_BIN, OP_CLOSE, OP_PING, OP_PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA


class WsClosed(ConnectionError):
    pass


def _split_url(url):
    scheme, rest = url.split('://', 1)
    hostport, _, path = rest.partition('/')
    host, _, port = hostport.partition(':')
    tls = scheme == 'wss'
    return host, int(port) if port else (443 if tls else 80), '/' + path, tls


def _ssl_context():
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except Exception:
        pass
    extra = os.environ.get('FEED_WS_CAFILE')                 # a test server's own certificate (loadtest.py); never set live
    if extra:
        try: ctx.load_verify_locations(extra)
        except Exception: pass
    return ctx


def frame(op, payload=b'', mask=True):
    """one client frame (masked, as RFC 6455 §5.3 requires of a client)."""
    n = len(payload); h = bytes([0x80 | op])
    if n < 126: h += bytes([(0x80 if mask else 0) | n])
    elif n < 65536: h += bytes([(0x80 if mask else 0) | 126]) + struct.pack('>H', n)
    else: h += bytes([(0x80 if mask else 0) | 127]) + struct.pack('>Q', n)
    if not mask: return h + payload
    m = os.urandom(4)
    return h + m + bytes(b ^ m[i & 3] for i, b in enumerate(payload))


class BulkWebSocket(object):
    """connect(); then recv_frames() -> a list of (opcode, payload_bytes) per chunk (empty on timeout); send()/ping()/pong()."""
    def __init__(self, url, connect_timeout=10.0, recv_timeout=5.0, rcvbuf=RCVBUF_BYTES, recv_bytes=RECV_BYTES):
        self.url = url; self.connect_timeout = connect_timeout; self.recv_timeout = recv_timeout
        self.rcvbuf = rcvbuf; self.recv_bytes = recv_bytes
        self.sock = None; self.tls = False; self.buf = b''; self.first_chunk = b''; self.frag_op = None; self.frag = []
        self.rcvbuf_got = None; self.chunks = 0; self.chunk_bytes = 0; self.chunk_max = 0; self.last_recv_ns = 0

    # ------------------------------------------------------------------ connect + handshake
    def connect(self):
        host, port, path, tls = _split_url(self.url)
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        if self.rcvbuf:
            for want in (self.rcvbuf, self.rcvbuf // 2, self.rcvbuf // 4, 1 << 20):
                try:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, want); break
                except OSError:
                    continue
            try: self.rcvbuf_got = s.getsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF)
            except OSError: self.rcvbuf_got = None
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.settimeout(self.connect_timeout)
        s.connect((host, port))
        if tls:
            s = _ssl_context().wrap_socket(s, server_hostname=host)
        self.sock = s; self.tls = tls
        key = base64.b64encode(os.urandom(16))
        req = (b'GET ' + path.encode() + b' HTTP/1.1\r\nHost: ' + host.encode() + (b'' if port in (80, 443) else b':%d' % port) +
               b'\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: ' + key + b'\r\nSec-WebSocket-Version: 13\r\n'
               b'User-Agent: volat-feed/2\r\n\r\n')
        s.sendall(req)
        resp = b''
        while b'\r\n\r\n' not in resp:
            d = s.recv(4096)
            if not d: raise WsClosed('handshake: connection closed')
            resp += d
            if len(resp) > 65536: raise WsClosed('handshake: response too long')
        head, _, rest = resp.partition(b'\r\n\r\n')
        lines = head.split(b'\r\n')
        if not lines or b' 101 ' not in lines[0]: raise WsClosed('handshake refused: %r' % lines[0][:120])
        want = base64.b64encode(hashlib.sha1(key + GUID).digest())
        acc = [l.split(b':', 1)[1].strip() for l in lines[1:] if l.lower().startswith(b'sec-websocket-accept')]
        if not acc or acc[0] != want: raise WsClosed('handshake: bad Sec-WebSocket-Accept')
        self.first_chunk = rest                            # bytes after the handshake are FRAME bytes, already received:
        if rest: self.last_recv_ns = time.time_ns()        # the reader takes them as its first chunk, with this stamp
        s.settimeout(self.recv_timeout)
        return self

    def take_first_chunk(self):
        """the frame bytes that arrived in the same read as the handshake response, once, as a chunk of their own (b'' when
        none did). The reader MUST push them through its normal path before its first socket read: nothing else will wake it
        for bytes it already holds, and on a quiet stream the next chunk can be minutes away (11 Sep: 4 of 8 connections in
        feed_test.MainStartUnits sat at msgs=0, five frames each in hand). Counted as a chunk, like recv_chunk's."""
        d = self.first_chunk
        if not d: return b''
        self.first_chunk = b''
        self.chunks += 1; n = len(d); self.chunk_bytes += n
        if n > self.chunk_max: self.chunk_max = n
        return d

    # ------------------------------------------------------------------ sends (masked)
    def send_frame(self, op, payload=b''):
        self.sock.sendall(frame(op, payload, mask=True))

    def send_text(self, text):
        self.send_frame(OP_TEXT, text.encode() if isinstance(text, str) else text)

    def ping(self, payload=b''):
        self.send_frame(OP_PING, payload)

    def pong(self, payload=b''):
        self.send_frame(OP_PONG, payload)

    def close(self):
        try:
            if self.sock is not None:
                try: self.send_frame(OP_CLOSE, struct.pack('>H', 1000))
                except Exception: pass
                self.sock.close()
        finally:
            self.sock = None

    # ------------------------------------------------------------------ the bulk read
    def recv_chunk(self):
        """one socket read (up to recv_bytes). Returns the chunk (b'' on a read timeout). Raises WsClosed at EOF."""
        try:
            d = self.sock.recv(self.recv_bytes)
        except socket.timeout:
            return b''
        except ssl.SSLWantReadError:
            return b''
        if not d: raise WsClosed('Connection to remote host was lost.')
        self.last_recv_ns = time.time_ns()
        self.chunks += 1; n = len(d); self.chunk_bytes += n
        if n > self.chunk_max: self.chunk_max = n
        return d

    def recv_chunk_nb(self):
        """the selector path: the socket is non-blocking; one read, or b'' when nothing is ready (WANT_READ / EAGAIN).
        Raises WsClosed at EOF. After a TLS read, more decrypted bytes may sit in the TLS layer (pending()): the caller loops
        while pending() > 0, since the selector does not wake for them."""
        try:
            d = self.sock.recv(self.recv_bytes)
        except (ssl.SSLWantReadError, ssl.SSLWantWriteError, BlockingIOError, InterruptedError):
            return b''
        except socket.timeout:
            return b''
        if not d: raise WsClosed('Connection to remote host was lost.')
        self.last_recv_ns = time.time_ns()
        self.chunks += 1; n = len(d); self.chunk_bytes += n
        if n > self.chunk_max: self.chunk_max = n
        return d

    def tls_pending(self):
        try: return self.sock.pending() if self.tls and self.sock is not None else 0
        except Exception: return 0

    def decode(self, chunk):
        """append a chunk; return every complete frame as [(op, payload)] in wire order (continuations re-assembled)."""
        buf = self.buf + chunk if self.buf else chunk
        out = []; i = 0; n = len(buf)
        while n - i >= 2:
            b0 = buf[i]; b1 = buf[i + 1]
            fin = b0 & 0x80; op = b0 & 0x0f; masked = b1 & 0x80; ln = b1 & 0x7f; off = i + 2
            if ln == 126:
                if n - off < 2: break
                ln = struct.unpack_from('>H', buf, off)[0]; off += 2
            elif ln == 127:
                if n - off < 8: break
                ln = struct.unpack_from('>Q', buf, off)[0]; off += 8
            if masked: off += 4                              # a server must not mask (RFC 6455 §5.1); tolerated, unmasked below
            end = off + ln
            if end > n: break
            payload = buf[off:end]
            if masked:
                m = buf[off - 4:off]; payload = bytes(b ^ m[k & 3] for k, b in enumerate(payload))
            i = end
            if op == OP_CONT:
                self.frag.append(payload)
                if fin:
                    out.append((self.frag_op, b''.join(self.frag))); self.frag_op = None; self.frag = []
            elif op in (OP_TEXT, OP_BIN):
                if fin: out.append((op, payload))
                else: self.frag_op = op; self.frag = [payload]
            else:
                out.append((op, payload))                    # control frames are never fragmented
        self.buf = buf[i:] if i < n else b''
        return out

    def recv_frames(self):
        """one chunk -> its frames; [] when the read timed out."""
        chunk = self.recv_chunk()
        if not chunk: return []
        return self.decode(chunk)

    # ------------------------------------------------------------------ the backlog
    def backlog_bytes(self, include_tls=False):
        """bytes received by the kernel and not yet read by this client: the queue that grows when the reader falls behind.
        FIONREAD is a kernel call, safe from any thread (the health ticker); include_tls adds the TLS layer's decrypted,
        unread bytes (SSL_pending) -- ONLY from the reader's own thread (OpenSSL's SSL object is not thread-safe).
        None when the socket is gone."""
        s = self.sock
        if s is None: return None
        try:
            b = bytearray(4); fcntl.ioctl(s.fileno(), termios.FIONREAD, b)
            n = struct.unpack('i', bytes(b))[0]
        except Exception:
            return None
        if include_tls and self.tls:
            try: n += s.pending()
            except Exception: pass
        return n + len(self.buf)
