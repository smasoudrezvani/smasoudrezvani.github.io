"""Serve the built site from _site, for this computer or for a phone on the same Wi-Fi.

Unlike ``python -m http.server`` it answers byte-range requests, which iPhones need to play video.
"""

import argparse
import functools
import logging
import re
import shutil
import socket
import sys
import webbrowser
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import BinaryIO

LOG = logging.getLogger("serve")
SITE = Path(__file__).resolve().parents[2] / "_site"


class RangeHandler(SimpleHTTPRequestHandler):
    """Static file handler that also serves a single byte range and logs nothing."""

    _left: int | None = None

    def send_head(self) -> BinaryIO | None:
        """Send the headers, for a byte range if one was asked for.

        Returns:
            The open file to copy from, or None if the response is already complete.
        """
        self._left = None
        path = Path(self.translate_path(self.path))
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if not match or not any(match.groups()) or not path.is_file():
            return super().send_head()
        size = path.stat().st_size
        first, last = match.groups()
        start = int(first) if first else max(size - int(last), 0)
        end = min(int(last), size - 1) if first and last else size - 1
        if start > end:
            self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
            return None
        handle = path.open("rb")
        handle.seek(start)
        self._left = end - start + 1
        self.send_response(HTTPStatus.PARTIAL_CONTENT)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(self._left))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        return handle

    def copyfile(self, source: BinaryIO, outputfile: BinaryIO) -> None:
        """Copy the file, or the requested part of it, to the browser.

        Args:
            source: Open file.
            outputfile: Response stream.
        """
        try:
            if self._left is None:
                shutil.copyfileobj(source, outputfile)
                return
            while self._left > 0 and (chunk := source.read(min(65536, self._left))):
                outputfile.write(chunk)
                self._left -= len(chunk)
        except ConnectionError:
            pass  # browsers drop video requests whenever they have enough

    def log_message(self, format: str, *args: object) -> None:
        """Keep the window quiet."""


def make_server(site: Path, host: str, port: int) -> ThreadingHTTPServer:
    """Create a server for a folder.

    Args:
        site: Folder to serve.
        host: Address to listen on.
        port: Port to listen on; 0 picks a free one.

    Returns:
        The server, not yet running.
    """
    return ThreadingHTTPServer(
        (host, port), functools.partial(RangeHandler, directory=str(site))
    )


def lan_addresses() -> list[str]:
    """Find this computer's addresses on the local network.

    Returns:
        IPv4 addresses, the one most likely to work first.
    """
    found: list[str] = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
        try:
            probe.connect(
                ("192.0.2.1", 1)
            )  # a reserved documentation address: nothing is sent
            found.append(probe.getsockname()[0])
        except OSError:
            pass
    for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
        if not info[4][0].startswith("127.") and info[4][0] not in found:
            found.append(info[4][0])
    return found


def main() -> None:
    """Serve until the window is closed."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--port", type=int, default=4000)
    parser.add_argument(
        "--lan",
        action="store_true",
        help="let phones on the same network open the site",
    )
    parser.add_argument(
        "--open", action="store_true", help="open the site in this computer's browser"
    )
    args = parser.parse_args()
    if not (SITE / "index.html").exists():
        sys.exit("No build in _site yet. Run _design_lab/tools/build_preview.py first.")
    server = make_server(SITE, "0.0.0.0" if args.lan else "127.0.0.1", args.port)
    LOG.info("Preview on this computer: http://localhost:%d/", args.port)
    if args.lan:
        LOG.info("On your phone (same Wi-Fi), try:")
        for address in lan_addresses():
            LOG.info("    http://%s:%d/", address, args.port)
        LOG.info("If Windows asks, allow access on private networks only.")
    LOG.info("Close this window to stop.")
    if args.open:
        webbrowser.open(f"http://localhost:{args.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
