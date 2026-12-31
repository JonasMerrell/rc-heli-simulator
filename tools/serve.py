#!/usr/bin/env python3
"""Serve the two apps in dist/www, and nothing else, gzipped and revalidated by ETag:
the flight simulator at / and the rock crawler at /crawler.

usage: serve.py [port] [address]      (default 4180 127.0.0.1)
"""
import gzip, hashlib, sys, threading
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


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    timeout = 60

    def do_GET(self):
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


port = int(sys.argv[1]) if len(sys.argv) > 1 else 4180
host = sys.argv[2] if len(sys.argv) > 2 else "127.0.0.1"
ThreadingHTTPServer((host, port), Handler).serve_forever()
