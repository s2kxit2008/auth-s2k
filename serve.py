#!/usr/bin/env python3
"""Static host for the LegitAuth front-end mirror.

Usage:
    python serve.py [port]
    open http://127.0.0.1:8090

Serves the mirrored pages with a small SPA fallback so client-side dashboard
routes such as /apps/123 resolve to the app shell instead of a 404.
"""

import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.abspath(__file__))

# Routes that belong to the authenticated app shell.
APP_ROUTES = {
    "home",
    "workspace",
    "apps",
    "analytics",
    "managers",
    "member",
    "resellers",
    "settings",
    "plans",
    "audit-log",
    "discord-bot",
    "pricing",
    "SDK-documentation",
    "dashboard",
    "admin",
}


class MirrorHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def translate_path(self, path):
        local = super().translate_path(path)

        # Existing file or directory: serve normally.
        if os.path.exists(local):
            return local

        # Client-side app route: fall back to the app shell.
        clean = path.split("?", 1)[0].split("#", 1)[0]
        parts = [part for part in clean.split("/") if part]
        if parts and parts[0] in APP_ROUTES and not os.path.splitext(parts[-1])[1]:
            return os.path.join(ROOT, "home", "index.html")

        return local

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8090
    server = ThreadingHTTPServer(("127.0.0.1", port), MirrorHandler)
    print(f"Serving {ROOT}")
    print(f"http://127.0.0.1:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
