"""Open every page of the built site in a real browser, try its header and save screenshots.

From the repository root, after build_preview.py::

    uv run --no-project --with playwright python _design_lab/tools/check_site.py
    uv run --no-project --with playwright python _design_lab/tools/check_site.py --engine webkit

``webkit`` (Safari's engine) and ``firefox`` need ``playwright install webkit firefox`` once.
"""

import argparse
import logging
import sys
import tempfile
import threading
from pathlib import Path

from playwright.sync_api import Browser, Page, sync_playwright
from serve import SITE, make_server

LOG = logging.getLogger("check_site")
PAGES = {
    "home": "/",
    "projects": "/projects/",
    "notes": "/notes/",
    "publications": "/publications/",
    "reading-list": "/reading-list/",
    "rl": "/notes/reinforcement-learning/",
    "game-theory": "/notes/game-theory/",
    "ddia": "/notes/ddia/",
    "ml-papers": "/notes/ml-papers/",
    "muon-post": "/blog/2026/muon-optimizer/",
    "cv": "/cv/",
    "text2sql": "/projects/text2sql-grpo/",
    "muon": "/projects/muon/",
    "mind-ltr": "/projects/mind-ltr/",
    "triage": "/projects/ticket-triage/",
}
SIZES = {
    "desktop": {"width": 1440, "height": 900},
    "phone": {"width": 390, "height": 844},
}
# Already true of the site before the redesign: a plugin error on the Muon post, and jQuery-dependent image fallbacks.
KNOWN_ERRORS = ("$ is not defined", "Can't find variable: $", "$ is undefined")
# Also older than the redesign: the pseudocode block on the Muon post in Safari's engine.
MUON_PSEUDOCODE = "Expected an atom"


class Report:
    """Collects pass and fail results."""

    def __init__(self) -> None:
        """Start empty."""
        self.total = 0
        self.failed: list[str] = []

    def check(self, name: str, ok: bool, detail: object = "") -> None:
        """Record one result and show it if it failed.

        Args:
            name: What was checked.
            ok: Whether it behaved.
            detail: Value to show with a failure.
        """
        self.total += 1
        if not ok:
            self.failed.append(name)
            LOG.info("FAIL %s %s", name, detail)


def pixels(page: Page, selector: str) -> str:
    """Return a canvas as a data URL, to see whether it changed.

    Args:
        page: Open page.
        selector: Canvas selector.

    Returns:
        The canvas content.
    """
    return page.eval_on_selector(selector, "c => c.toDataURL()")


def find_dot(page: Page, canvas: str) -> tuple[float, float] | None:
    """Move across a canvas until a tooltip appears.

    Args:
        page: Open page.
        canvas: Canvas selector.

    Returns:
        The point, or None.
    """
    box = page.locator(canvas).bounding_box()
    y = box["y"] + 30
    while y < min(box["y"] + box["height"], 830):
        x = box["x"] + box["width"] * 0.3
        while x < box["x"] + box["width"] - 5:
            page.mouse.move(x, y)
            if not page.evaluate("() => document.querySelector('.tip').hidden"):
                return x, y
            x += 11
        y += 11
    return None


def screenshots(
    browser: Browser, device: dict, base: str, out: Path, report: Report
) -> None:
    """Visit every page in both sizes and themes, saving screenshots.

    Args:
        browser: Running browser.
        device: Extra context options for phones.
        base: Address of the served site.
        out: Folder for the screenshots.
        report: Result collector.
    """
    for size, theme in [
        ("desktop", "dark"),
        ("desktop", "light"),
        ("phone", "dark"),
        ("phone", "light"),
    ]:
        options = device if size == "phone" else {}
        context = browser.new_context(**{**options, "viewport": SIZES[size]})
        context.add_init_script(f"localStorage.setItem('theme', '{theme}')")
        page = context.new_page()
        errors: list[str] = []
        page.on("pageerror", lambda e, log=errors: log.append(e.message))
        for name, path in PAGES.items():
            errors.clear()
            page.goto(base + path, wait_until="load")
            page.wait_for_timeout(3500)
            page.screenshot(path=out / f"{size}_{theme}_{name}.png")
            overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth"
            )
            report.check(
                f"{size} {theme} {name}: nothing sticks out sideways",
                overflow <= 0,
                overflow,
            )
            new = [
                e
                for e in errors
                if not e.startswith(KNOWN_ERRORS)
                and not (name == "muon-post" and (len(e) < 3 or MUON_PSEUDOCODE in e))
            ]
            report.check(f"{size} {theme} {name}: no script errors", not new, new[:3])
        context.close()


def interactions(browser: Browser, base: str, report: Report) -> None:
    """Use each header the way a visitor would.

    Args:
        browser: Running browser.
        base: Address of the served site.
        report: Result collector.
    """

    def open_page(path: str, motion: str = "no-preference") -> Page:
        for context in browser.contexts:
            context.close()  # many animating tabs slow everything down
        page = browser.new_context(
            viewport=SIZES["desktop"], reduced_motion=motion
        ).new_page()
        page.goto(base + path, wait_until="load")
        page.wait_for_timeout(2000)
        return page

    def theme(page: Page) -> str:
        return page.evaluate("() => document.documentElement.dataset.theme")

    page = open_page("/")
    report.check("first visit is dark", theme(page) == "dark", theme(page))
    page.click("#light-toggle")
    page.wait_for_timeout(700)
    report.check("theme button switches to light", theme(page) == "light", theme(page))

    page = open_page("/")
    video = ".headhero video"
    plays = page.eval_on_selector(video, "v => v.readyState > 0")
    if plays:
        page.click(".hh-pause")
        report.check(
            "pause button pauses", page.eval_on_selector(video, "v => v.paused")
        )
        page.click(".hh-pause")
        page.wait_for_timeout(500)
        report.check(
            "play button resumes", not page.eval_on_selector(video, "v => v.paused")
        )
    else:
        LOG.info("SKIP video checks: this browser build cannot decode the video here")
    page.click(".hh-main")
    page.wait_for_timeout(1500)
    top = page.evaluate(
        "() => document.querySelector('#content').getBoundingClientRect().top"
    )
    report.check(
        "'Selected work' scrolls to the text", 30 <= top <= 100, round(top)
    )

    for path, canvas in [("/projects/", "#map canvas"), ("/notes/", "#orbit canvas")]:
        page = open_page(path, "reduce")
        dot = find_dot(page, canvas)
        report.check(f"{path}: hovering a dot names it", dot is not None)
        if dot is None:
            continue
        before, url = pixels(page, canvas), page.url
        page.mouse.down()
        page.mouse.move(dot[0] + 140, dot[1] + 70, steps=12)
        page.mouse.up()
        page.wait_for_timeout(700)
        report.check(
            f"{path}: dragging moves it and stays on the page",
            page.url == url and before != pixels(page, canvas),
        )
        page = open_page(path, "reduce")
        dot = find_dot(page, canvas)
        if dot:
            page.mouse.down()
            page.mouse.up()
            page.wait_for_timeout(1500)
            report.check(
                f"{path}: clicking a dot opens its page", page.url != url, page.url
            )

    for path, stage, spot in [
        ("/notes/ml-papers/", ".hero-full", (0.68, 0.55)),
        ("/publications/", ".hero-full", (0.78, 0.3)),
        ("/blog/2026/muon-optimizer/", "#race", (0.68, 0.55)),
    ]:
        page = open_page(path)
        page.wait_for_timeout(3000)
        canvas = page.locator(f"{stage} canvas").last
        canvas.scroll_into_view_if_needed()
        box = canvas.bounding_box()
        before = page.inner_text(f"{stage} .muon")
        page.mouse.click(
            box["x"] + box["width"] * spot[0], box["y"] + box["height"] * spot[1]
        )
        page.wait_for_timeout(150)
        report.check(
            f"{path}: clicking restarts the optimisers",
            before != page.inner_text(f"{stage} .muon"),
            before,
        )

    for path, spot in [
        ("/notes/reinforcement-learning/", (0.8, 0.8)),
        ("/notes/game-theory/", (0.68, 0.45)),
    ]:
        page = open_page(path, "reduce")
        box = page.locator("#scene canvas").bounding_box()
        before = pixels(page, "#scene canvas")
        page.mouse.click(
            box["x"] + box["width"] * spot[0], box["y"] + box["height"] * spot[1]
        )
        page.wait_for_timeout(300)
        report.check(
            f"{path}: clicking changes the picture",
            before != pixels(page, "#scene canvas"),
        )

    page = open_page("/reading-list/")
    report.check(
        "/reading-list/: hovering a dot shows the paper",
        find_dot(page, "#scene canvas") is not None,
    )


def main() -> None:
    """Serve _site, run everything and report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--engine", choices=["edge", "chromium", "webkit", "firefox"], default="edge"
    )
    parser.add_argument(
        "--out", type=Path, default=Path(tempfile.gettempdir()) / "site-check"
    )
    args = parser.parse_args()
    if not (SITE / "index.html").exists():
        sys.exit("No build in _site yet. Run _design_lab/tools/build_preview.py first.")
    out = args.out / args.engine
    out.mkdir(parents=True, exist_ok=True)
    server = make_server(SITE, "127.0.0.1", 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    report = Report()
    with sync_playwright() as p:
        if args.engine == "edge":
            browser = p.chromium.launch(
                channel="msedge", args=["--autoplay-policy=no-user-gesture-required"]
            )
        else:
            browser = getattr(p, args.engine).launch()
        device = {
            "edge": p.devices["Pixel 7"],
            "chromium": p.devices["Pixel 7"],
            "webkit": p.devices["iPhone 13"],
            "firefox": {},
        }[args.engine]
        device = {k: v for k, v in device.items() if k != "default_browser_type"}
        screenshots(browser, device, base, out, report)
        interactions(browser, base, report)
        browser.close()
    server.shutdown()
    LOG.info(
        "%s: %d of %d checks passed. Screenshots: %s",
        args.engine,
        report.total - len(report.failed),
        report.total,
        out,
    )
    sys.exit(1 if report.failed else 0)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
