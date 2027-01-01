#!/usr/bin/env python3
"""Serve the two apps in dist/www, and nothing else, gzipped and revalidated by ETag:
the flight simulator at / and the rock crawler at /crawler. At /crawler/ws it passes messages between
people who drive together (a WebSocket; web/net.js is the other end).

usage: serve.py [port] [address]      (default 4180 127.0.0.1)
"""
import base64, binascii, collections, gzip, hashlib, json, socket, struct, sys, threading, time, unicodedata
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WWW = Path(__file__).resolve().parent.parent / "dist/www"
PAGES = {"/": "heli-sim.html", "/index.html": "heli-sim.html", "/heli-sim.html": "heli-sim.html",
         "/crawler": "rock-crawler.html", "/crawler/": "rock-crawler.html", "/rock-crawler.html": "rock-crawler.html"}
lock = threading.Lock()
cache = {}


def page(name):
    st = (WWW / name).stat()
    stamp = (st.st_mtime_ns, st.st_size)
    with lock:
        if cache.get(name, {}).get("stamp") != stamp:
            raw = (WWW / name).read_bytes()
            cache[name] = dict(stamp=stamp, raw=raw, gz=gzip.compress(raw, 6),
                               tag=hashlib.sha256(raw).hexdigest()[:20])
        return cache[name]


# ---- Driving together. Text messages are JSON and always arrive; binary ones are positions, where only the newest counts.
VERSION = 1
ROOM_SIZE, CONNECTIONS = 8, 64
MAX_TEXT, MAX_BINARY, MAX_INFO, MAX_EVENT = 8192, 2048, 4096, 512      # bytes
HELLO_TIME, PING_EVERY, SILENT = 5, 2.5, 8                             # seconds
QUEUE, QUEUE_BYTES = 256, 512 * 1024                                   # JSON waiting for one slow client
CONT, TEXT, BINARY, CLOSE, PING, PONG = 0, 1, 2, 8, 9, 10


class Bad(Exception):
    """The client broke the rules: close with this code, after saying sorry if `why` is given."""
    def __init__(self, code, why=None):
        self.code, self.why = code, why


class Bucket:
    """Allows `rate` things per second, and `burst` at once."""
    def __init__(self, rate, burst):
        self.rate, self.burst, self.left, self.at = rate, burst, burst, time.monotonic()

    def take(self):
        now = time.monotonic()
        self.left, self.at = min(self.burst, self.left + (now - self.at) * self.rate), now
        if self.left < 1:
            return False
        self.left -= 1
        return True


def frame(op, data):
    n = len(data)
    head = bytes([0x80 | op, n]) if n < 126 else struct.pack("!BBH", 0x80 | op, 126, n) if n < 65536 else struct.pack("!BBQ", 0x80 | op, 127, n)
    return head + data


def pack(message):
    return frame(TEXT, json.dumps(message, separators=(",", ":"), allow_nan=False).encode())


def no_constant(name):
    raise ValueError(name)      # NaN and Infinity are not JSON, and would break the others


def unpack(data):
    try:
        text = data.decode()
    except UnicodeDecodeError:
        raise Bad(1007)
    try:
        m = json.loads(text, parse_constant=no_constant)
        json.dumps(m, allow_nan=False)      # 1e999
    except (ValueError, RecursionError):
        raise Bad(1008, "bad")
    if not isinstance(m, dict) or deep(m):
        raise Bad(1008, "bad")
    return m


def deep(value, levels=16):
    inside = value.values() if isinstance(value, dict) else value if isinstance(value, list) else ()
    return levels == 0 or any(deep(v, levels - 1) for v in inside)


def clean(text, length):
    """One line without odd characters."""
    if not isinstance(text, str):
        return ""
    text = "".join(" " if c.isspace() else c for c in text if c.isspace() or unicodedata.category(c)[0] != "C")
    return " ".join(text.split())[:length].strip()


def small(value, limit):
    return len(json.dumps(value, separators=(",", ":"))) <= limit


def say(line):
    try:
        print(line, flush=True)
    except (OSError, ValueError):
        pass


class Room:
    def __init__(self, name):
        self.name, self.players, self.last = name, (), 0

    def new_id(self):
        """The next of 1 to 255 that is free, so that an id is not used again right away."""
        used = {p.id for p in self.players}
        while True:
            self.last = self.last % 255 + 1
            if self.last not in used:
                return self.last

    def free_name(self, name, me=None):
        taken = {p.name.casefold() for p in self.players if p is not me}
        new, n = name, 2
        while new.casefold() in taken:
            tail = f" {n}"
            new, n = name[:16 - len(tail)].rstrip() + tail, n + 1
        return new

    def tell(self, message, but=None):
        data = pack(message)
        for p in self.players:
            if p is not but:
                p.put(data)


rooms = {}
rooms_lock = threading.Lock()       # held to change who is where, never while sending
online = threading.BoundedSemaphore(CONNECTIONS)


class Client:
    """One connection. The thread that made it reads; a second one writes, so that a slow client only holds up itself."""
    def __init__(self, sock, rfile):
        self.sock, self.rfile = sock, rfile
        self.id, self.name, self.info, self.key, self.room = 0, "", {}, "", None
        self.wake = threading.Condition()
        self.texts, self.bytes, self.states, self.pongs = collections.deque(), 0, {}, collections.deque(maxlen=4)
        self.closing, self.gone = None, False
        self.born = self.heard = time.monotonic()
        self.frames, self.jsons, self.events = Bucket(90, 400), Bucket(20, 60), Bucket(10, 20)

    # -- writing
    def put(self, data):
        with self.wake:
            self.texts.append(data)
            self.bytes += len(data)
            full = len(self.texts) > QUEUE or self.bytes > QUEUE_BYTES
            self.wake.notify()
        if full:
            self.kill()

    def put_state(self, sender, data):
        with self.wake:
            self.states[sender] = data
            self.wake.notify()

    def close(self, code):
        """Sends what is waiting, then says goodbye."""
        with self.wake:
            if self.closing is None:
                self.closing = code
            self.wake.notify()

    def kill(self):
        with self.wake:
            self.gone = True
            self.wake.notify()
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    def write(self):
        ping = self.born + PING_EVERY
        try:
            while True:
                with self.wake:
                    while not (self.gone or self.texts or self.states or self.pongs or self.closing is not None):
                        left = ping - time.monotonic()
                        if left <= 0:
                            break
                        self.wake.wait(left)
                    if self.gone:
                        return
                    parts = [*self.pongs, *self.texts, *self.states.values()]
                    self.pongs.clear(), self.texts.clear(), self.states.clear()
                    self.bytes, closing = 0, self.closing
                now = time.monotonic()
                if now >= ping:
                    ping = now + PING_EVERY
                    if now - self.heard > SILENT or (not self.room and now - self.born > HELLO_TIME):
                        return self.kill()
                    parts.append(frame(PING, b""))
                if closing is not None:
                    parts.append(frame(CLOSE, struct.pack("!H", closing)))
                self.sock.sendall(b"".join(parts))
                if closing is not None:
                    return self.sock.shutdown(socket.SHUT_WR)
        except OSError:
            self.kill()

    # -- reading
    def exactly(self, n):
        data = self.rfile.read(n) if n else b""
        if len(data) < n:
            raise ConnectionError
        return data

    def message(self):
        """The next whole message as (opcode, bytes), or None once the client closes. Answers pings on the way."""
        kind, parts, size = None, [], 0
        while True:
            a, b = self.exactly(2)
            op, fin, n = a & 15, a & 0x80, b & 127
            if a & 0x70 or not b & 0x80 or op not in (CONT, TEXT, BINARY, CLOSE, PING, PONG):
                raise Bad(1002)
            if op >= CLOSE:
                if n > 125 or not fin:
                    raise Bad(1002)
            elif (op == CONT) == (kind is None):
                raise Bad(1002)
            if n > 125:
                wide = n == 127
                n = int.from_bytes(self.exactly(8 if wide else 2), "big")
                if n < (65536 if wide else 126):
                    raise Bad(1002)
            if op in (TEXT, BINARY):
                kind = op
            if op < CLOSE and size + n > (MAX_TEXT if kind == TEXT else MAX_BINARY):
                raise Bad(1009)
            mask, data = self.exactly(4), self.exactly(n)
            data = (int.from_bytes(data, "big") ^ int.from_bytes((mask * (n // 4 + 1))[:n], "big")).to_bytes(n, "big")
            self.heard = time.monotonic()
            if not self.frames.take():
                raise Bad(1008)
            if op == CLOSE:
                return self.closed(data)
            if op == PING:
                with self.wake:
                    self.pongs.append(frame(PONG, data))
                    self.wake.notify()
            if op >= CLOSE:
                continue
            parts.append(data)
            size += n
            if fin:
                return kind, b"".join(parts)

    def closed(self, data):
        code = struct.unpack("!H", data[:2])[0] if len(data) > 1 else 1000
        if len(data) == 1 or not (1000 <= code <= 1014 and code not in (1004, 1005, 1006) or 3000 <= code <= 4999):
            raise Bad(1002)
        try:
            data[2:].decode()
        except UnicodeDecodeError:
            raise Bad(1007)
        self.close(code)

    def run(self):
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 32768)     # old positions wait here where they can be dropped, not in the kernel
        self.sock.settimeout(SILENT)
        writer = threading.Thread(target=self.write, daemon=True)
        writer.start()
        try:
            try:
                while (m := self.message()) is not None:
                    self.on_text(unpack(m[1])) if m[0] == TEXT else self.on_state(m[1])
            except Bad as e:
                if e.why:
                    self.put(pack({"t": "sorry", "why": e.why}))
                self.close(e.code)
            self.leave()
            # Closing with unread bytes would throw away the goodbye, so read on for a moment.
            self.sock.settimeout(1)
            until = time.monotonic() + 1
            while time.monotonic() < until and self.rfile.read1(65536):
                pass
        except (OSError, ValueError):
            pass
        finally:
            self.leave()
            self.kill()
            writer.join(3)

    # -- what it says
    def on_state(self, data):
        room = self.room
        if room and data:
            out = frame(BINARY, bytes([self.id]) + data)
            for p in room.players:
                if p is not self:
                    p.put_state(self.id, out)

    def on_text(self, m):
        if not self.jsons.take():
            raise Bad(1008)
        t = m.get("t")
        if not self.room:
            if t != "hello":
                raise Bad(1008, "bad")
            return self.join(m)
        if t == "info" and isinstance(m.get("info"), dict):
            info = m["info"]
            if not small(info, MAX_INFO):
                return
            with rooms_lock:
                self.info = info
                self.room.tell({"t": "info", "id": self.id, "info": info}, self)
        elif t == "name":
            with rooms_lock:
                self.name = self.room.free_name(clean(m.get("name"), 16) or "Driver", self)
                self.room.tell({"t": "name", "id": self.id, "name": self.name})     # to itself too: it may have got a number
        elif t == "event":
            kind, data = clean(m.get("kind"), 16), m.get("data")
            if kind and small(data, MAX_EVENT) and self.events.take():
                with rooms_lock:
                    self.room.tell({"t": "event", "from": self.id, "kind": kind, "data": data}, self)
        elif t == "ping" and isinstance(m.get("n"), (int, float)):
            self.put(pack({"t": "pong", "n": m["n"]}))

    def join(self, m):
        if m.get("v") != VERSION:
            raise Bad(1008, "version")
        key = m.get("key") if isinstance(m.get("key"), str) else ""
        title = clean(m.get("room"), 24) or "everyone"
        with rooms_lock:
            # Someone who lost the connection and is back before we noticed: the old one goes first.
            old = [p for r in rooms.values() for p in r.players if key and p.key == key]
        for p in old:
            p.leave()
            p.kill()
        with rooms_lock:
            room = rooms.get(title.casefold()) or Room(title)
            if len(room.players) >= ROOM_SIZE:
                raise Bad(1008, "full")
            rooms[title.casefold()] = room
            info = m.get("info")
            self.id, self.key = room.new_id(), key
            self.info = info if isinstance(info, dict) and small(info, MAX_INFO) else {}
            self.name = room.free_name(clean(m.get("name"), 16) or "Driver")
            who = lambda p: {"id": p.id, "name": p.name, "info": p.info}
            self.put(pack({"t": "welcome", "id": self.id, "name": self.name, "room": room.name, "players": [who(p) for p in room.players]}))
            room.tell({"t": "join", "player": who(self)})
            room.players += (self,)
            self.room = room
            n = len(room.players)
        say(f"join {self.name} ({room.name}, {n})")

    def leave(self):
        with rooms_lock:
            room = self.room
            if not room or self not in room.players:
                return
            room.players = tuple(p for p in room.players if p is not self)
            for p in room.players:
                with p.wake:
                    p.states.pop(self.id, None)
            room.tell({"t": "leave", "id": self.id})
            n = len(room.players)
            if not n:
                rooms.pop(room.name.casefold(), None)
        say(f"leave {self.name} ({room.name}, {n})")


def same_site(origin, host):
    """A page from this server, or one opened from disk."""
    if origin in (None, "", "null") or origin.startswith("file:"):
        return True
    scheme, _, site = origin.lower().partition("://")
    port = {"http": ":80", "https": ":443"}.get(scheme)
    return bool(port and site) and site.removesuffix(port) == (host or "").lower().removesuffix(port)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60

    def do_GET(self):
        if self.path.split("?")[0] == "/crawler/ws":
            return self.do_socket()
        name = PAGES.get(self.path.split("?")[0])
        if not name:
            return self.send_error(404)
        try:
            p = page(name)
        except OSError:
            return self.send_error(503)
        same = p["tag"] in self.headers.get("If-None-Match", "")
        zipped = "gzip" in self.headers.get("Accept-Encoding", "")
        body = p["gz"] if zipped else p["raw"]
        self.send_response(304 if same else 200)
        self.send_header("ETag", f'W/"{p["tag"]}"')
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Vary", "Accept-Encoding")
        self.send_header("X-Content-Type-Options", "nosniff")
        if not same:
            self.send_header("Content-Type", "text/html; charset=utf-8")
            if zipped:
                self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not same and self.command == "GET":
            self.wfile.write(body)

    do_HEAD = do_GET

    def do_socket(self):
        self.close_connection = True
        h = self.headers
        key = h.get("Sec-WebSocket-Key", "").strip()
        try:
            good = len(base64.b64decode(key, validate=True)) == 16
        except (binascii.Error, ValueError):
            good = False
        upgrade = "websocket" in h.get("Upgrade", "").lower() and "upgrade" in h.get("Connection", "").lower()
        if self.command != "GET" or not upgrade or h.get("Sec-WebSocket-Version", "").strip() != "13":
            return self.refuse(426, {"Upgrade": "websocket", "Sec-WebSocket-Version": "13"})
        if not good:
            return self.refuse(400)
        if not same_site(h.get("Origin"), h.get("Host")):
            return self.refuse(403)
        if not online.acquire(blocking=False):
            return self.refuse(503)
        try:
            accept = hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()
            self.send_response_only(101)
            self.send_header("Upgrade", "websocket")
            self.send_header("Connection", "Upgrade")
            self.send_header("Sec-WebSocket-Accept", base64.b64encode(accept).decode())
            self.end_headers()
            Client(self.connection, self.rfile).run()
        except OSError:
            pass
        finally:
            online.release()

    def refuse(self, code, headers={}):
        self.send_response_only(code)
        for k, v in {**headers, "Content-Length": "0", "Connection": "close"}.items():
            self.send_header(k, v)
        self.end_headers()


class Server(ThreadingHTTPServer):
    request_queue_size = 64


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4180
    host = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
    Server((host, port), Handler).serve_forever()
