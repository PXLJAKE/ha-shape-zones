#!/usr/bin/env python3
"""Serve dist/ as a website root and request every link of the built site.

The built folder is expected at dist/shape-zones and is served at
/docs/shape-zones/, exactly like on the real website. Every internal link,
script, stylesheet and image of every page must answer with 200, and every
#anchor must exist on its target page. External links are not requested.
"""

from __future__ import annotations

import functools
from html.parser import HTMLParser
import http.server
from pathlib import Path
import shutil
import sys
import tempfile
import threading
from urllib.error import HTTPError
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import urlopen

PREFIX = "/docs/shape-zones/"
BUILT = Path(__file__).parent / "dist" / "shape-zones"


class Links(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if value is None:
                continue
            if name in ("href", "src"):
                self.links.append(value)
            elif name in ("id", "name"):
                self.ids.add(value)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        """Keep the output to the result lines."""


def main() -> int:
    if not BUILT.is_dir():
        print("run ./build.sh first", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as root:
        shutil.copytree(BUILT, Path(root) / PREFIX.strip("/"))
        handler = functools.partial(Quiet, directory=root)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"

        pages: dict[str, Links] = {}
        status: dict[str, int] = {}

        def fetch(url: str) -> int:
            if url not in status:
                try:
                    with urlopen(url) as res:
                        status[url] = res.status
                        body = res.read()
                        if "text/html" in res.headers.get("Content-Type", ""):
                            parser = Links()
                            parser.feed(body.decode("utf-8"))
                            pages[url] = parser
                except HTTPError as err:
                    status[url] = err.code
            return status[url]

        errors: list[str] = []
        outside: set[str] = set()
        todo = [base + PREFIX]
        seen: set[str] = set()
        checked = 0
        while todo:
            page = todo.pop()
            if page in seen:
                continue
            seen.add(page)
            if fetch(page) != 200:
                errors.append(f"{status[page]} {page}")
                continue
            for link in pages[page].links if page in pages else []:
                target, fragment = urldefrag(urljoin(page, link))
                parts = urlsplit(target)
                if parts.scheme not in ("http", "https") or not target.startswith(base):
                    continue
                checked += 1
                if link.startswith("/") and not parts.path.startswith(PREFIX):
                    outside.add(f"{link} (on {page})")
                code = fetch(target)
                if code != 200:
                    errors.append(f"{code} {link} (on {page})")
                    continue
                if target in pages:
                    if fragment and fragment not in pages[target].ids:
                        errors.append(f"missing anchor #{fragment} in {link} (on {page})")
                    todo.append(target)
        server.shutdown()

    for line in sorted(outside):
        errors.append(f"absolute link outside {PREFIX}: {line}")
    for line in errors:
        print("FAIL", line)
    print(f"{len(seen)} pages, {checked} internal links checked, {len(errors)} problem(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
