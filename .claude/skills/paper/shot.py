"""Screenshot one paper's header sheet and table row on the built site.

Run it after build_preview.py, with part or all of the paper's title:

    uv run --no-project --with playwright python .claude/skills/paper/shot.py "DeepSeek-R1:"
"""

import argparse
import logging
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "_design_lab" / "tools"))

from check_site import SIZES, find_mark
from serve import SITE, make_server

LOG = logging.getLogger("shot")


def main() -> None:
    """Serve _site and save the sheet and the open row in both window sizes."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("title", help="Part of the title that only this paper has")
    parser.add_argument(
        "--out", type=Path, default=Path(tempfile.gettempdir()) / "paper-shots"
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    if not (SITE / "index.html").exists():
        sys.exit("No build in _site yet. Run _design_lab/tools/build_preview.py first.")
    args.out.mkdir(parents=True, exist_ok=True)
    server = make_server(SITE, "127.0.0.1", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/reading-list/"
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        for size, viewport in SIZES.items():
            page = browser.new_page(viewport=viewport)
            page.goto(url, wait_until="load")
            page.wait_for_timeout(2500)
            row = page.locator("tr.paper-row", has_text=args.title)
            if row.count() != 1:
                sys.exit(f"{row.count()} rows match {args.title!r}; need exactly one.")
            title = row.locator("td").nth(1).inner_text().split("\n")[0].strip()
            # A paper still to be read has no sheet in the header.
            point = find_mark(page, title)
            LOG.info("%s: timeline mark %s", size, point)
            if point:
                page.mouse.click(*point)
                page.wait_for_timeout(2600)
                page.screenshot(path=args.out / f"{size}_sheet.png")
            row.locator(".expand-btn").click()
            row.evaluate("r => r.scrollIntoView({block: 'center'})")
            page.wait_for_timeout(500)
            page.screenshot(path=args.out / f"{size}_row.png")
            page.close()
        browser.close()
    server.shutdown()
    LOG.info("Screenshots: %s", args.out)


if __name__ == "__main__":
    main()
