"""Open every page of the built site in a real browser, try its header and save screenshots.

From the repository root, after build_preview.py::

    uv run --no-project --with playwright python _design_lab/tools/check_site.py
    uv run --no-project --with playwright python _design_lab/tools/check_site.py --engine webkit

``webkit`` (Safari's engine) and ``firefox`` need ``playwright install webkit firefox`` once.
"""

import argparse
import json
import logging
import sys
import tempfile
import threading
from collections.abc import Callable
from pathlib import Path

from playwright.sync_api import Browser, Page, Route, sync_playwright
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


def label(page: Page) -> str:
    """Return the header canvas's spoken description.

    Args:
        page: Open page.

    Returns:
        The aria-label.
    """
    return page.get_attribute("#scene canvas", "aria-label")


def find_mark(page: Page, title: str) -> tuple[float, float] | None:
    """Move along the timeline until the tooltip names a paper.

    Args:
        page: Open reading list page.
        title: Paper title.

    Returns:
        The point, or None.
    """
    box = page.locator("#scene canvas").bounding_box()
    y = box["y"] + box["height"] - 36
    while y > box["y"] + box["height"] - 125:
        x = box["x"] + box["width"] * 0.45
        while x < box["x"] + box["width"] - 8:
            page.mouse.move(x, y)
            page.evaluate(
                "() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))"
            )
            tip = page.evaluate(
                "() => { const t = document.querySelector('.tip'); return t.hidden ? '' : t.textContent }"
            )
            if tip == title:
                return x, y
            x += 12
        y -= 7
    return None


def drawn_over_text(page: Page) -> list[str]:
    """List the header texts that the drawing overlaps.

    Args:
        page: Open page with a canvas header.

    Returns:
        Text of each overlapped element.
    """
    return page.evaluate(
        """() => {
          const canvas = document.querySelector("#scene canvas");
          const ctx = canvas.getContext("2d");
          const base = canvas.getBoundingClientRect();
          const dpr = canvas.width / canvas.clientWidth;
          return [...document.querySelectorAll("#scene .over > *")].filter((el) => {
            const range = document.createRange();
            range.selectNodeContents(el);
            return [...range.getClientRects()].some((r) => {
              const data = ctx.getImageData((r.left - base.left) * dpr, (r.top - base.top) * dpr, r.width * dpr, r.height * dpr).data;
              return data.some((value, i) => i % 4 === 3 && value > 0);
            });
          }).map((el) => el.textContent.trim().slice(0, 30));
        }"""
    )


def paper_trail(page_for: Callable[..., Page], report: Report) -> None:
    """Use the Paper Trail header the way a visitor would.

    Args:
        page_for: Opens a page: path, motion and window size.
        report: Result collector.
    """
    path = "/reading-list/"
    page = page_for(path)
    link = page.locator("#navbar a.nav-link", has_text="Paper Trail")
    report.check(
        "menu: has Paper Trail",
        link.count() == 1 and link.get_attribute("href").endswith(path),
    )

    papers = json.loads(page.text_content("#hero-data"))["papers"]
    read = [p for p in papers if p["status"] != "to-read"]
    newest = max(p["year"] or 0 for p in read)
    report.check(
        f"{path}: starts with the newest paper",
        f", {newest}." in label(page),
        label(page),
    )
    report.check(
        f"{path}: only papers read or being read",
        f" 1 of {len(read)}:" in label(page),
        label(page),
    )
    scrim = page.eval_on_selector("#scene .scrim", "s => getComputedStyle(s).display")
    report.check(f"{path}: no fade over the drawing", scrim == "none", scrim)
    first = next(p for p in read if f": {p['title']}," in label(page))
    undated = next(p for p in read if not p["year"])
    older = next(p for p in read if p["title"].startswith('"Why Should I Trust You'))
    marks = [find_mark(page, p["title"]) for p in (older, first, undated)]
    ordered = all(marks) and marks[0][0] < marks[1][0] < marks[2][0]
    report.check(
        f"{path}: the timeline runs from old to new, then undated", ordered, marks
    )
    corner = page.locator("#scene canvas").bounding_box()
    page.mouse.click(corner["x"] + 10, corner["y"] + corner["height"] - 8)
    opened = page.locator("tr.detail-row:not(.hidden)").count()
    report.check(f"{path}: clicking empty space opens nothing", opened == 0, opened)

    rows = page.eval_on_selector_all(
        "tr.paper-row",
        "rows => rows.map(r => [r.dataset.status, r.cells[1].innerText.split('\\n')[0].trim()])",
    )
    counts = [
        len({title for status, title in rows if status == s})
        for s in ("done", "in-progress", "to-read")
    ]
    shown = [int(n) for n in page.locator("#scene .score b").all_inner_texts()]
    report.check(f"{path}: counts match the table", shown == counts, (shown, counts))
    report.check(
        f"{path}: the drawing stays clear of the text",
        not drawn_over_text(page),
        drawn_over_text(page),
    )

    wanted = next(p for p in read if p["title"].startswith('"Why Should I Trust You'))
    point = find_mark(page, wanted["title"])
    report.check(f"{path}: hovering a mark shows the paper", point is not None)
    if point:
        page.mouse.click(*point)
        page.wait_for_timeout(1500)
        report.check(
            f"{path}: clicking a mark brings up that paper",
            wanted["title"] in label(page),
            label(page),
        )
        report.check(
            f"{path}: a paper being read says so",
            label(page).startswith("In progress,"),
            label(page),
        )
        detail = f"#detail-{wanted['row']}"
        box = page.locator("#scene canvas").bounding_box()
        sheet = (box["x"] + box["width"] / 2 + 160, box["y"] + 150)
        page.click('[data-filter-status="to-read"]')
        page.mouse.click(*sheet)
        page.wait_for_timeout(600)
        row = f"tr.paper-row:has([data-target='detail-{wanted['row']}'])"
        shown_note = page.is_visible(row) and page.is_visible(detail)
        report.check(
            f"{path}: clicking the sheet opens the note, filters or not", shown_note
        )
        page.evaluate("() => scrollTo(0, 0)")
        page.wait_for_timeout(600)
        page.mouse.click(*sheet)
        page.wait_for_timeout(600)
        report.check(
            f"{path}: clicking again keeps the note open", page.is_visible(detail)
        )

    page = page_for(path)
    box = page.locator("#scene canvas").bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2 + 160, box["y"] + 150)
    held = label(page)
    page.wait_for_timeout(10500)
    report.check(
        f"{path}: resting on the sheet holds it", label(page) == held, label(page)
    )
    page.mouse.move(box["x"] + 5, box["y"] + 5)
    page.wait_for_timeout(6000)
    report.check(f"{path}: then the next paper comes", label(page) != held, label(page))

    # A long note in a short window: the sheet shrinks instead of running off the top.
    page = page_for(path, size={"width": 1280, "height": 640})
    wanted = next(p for p in read if p["title"].startswith("RandAugment"))
    point = find_mark(page, wanted["title"])
    if point:
        page.mouse.click(*point)
        page.mouse.move(5, 5)
        page.wait_for_timeout(1500)
    above = page.eval_on_selector(
        "#scene canvas",
        "c => c.getContext('2d').getImageData(c.width / 2, 0, c.width / 2, 10).data.some((v, i) => i % 4 === 3 && v > 0)",
    )
    report.check(
        f"{path}: a long note fits a short window", point is not None and not above
    )
    beside = page.eval_on_selector(
        "#scene canvas",
        """c => {
          const dpr = c.width / c.clientWidth;
          const left = (c.clientWidth / 2 + 440) * dpr;
          const data = c.getContext('2d').getImageData(left, 0, c.width - left, c.height - 140 * dpr).data;
          return data.some((v, i) => i % 4 === 3 && v > 0);
        }""",
    )
    report.check(f"{path}: a long note wraps inside the sheet", not beside)

    page = page_for(path)
    before = label(page)
    page.evaluate("() => scrollTo(0, 3000)")
    page.wait_for_timeout(10000)
    page.evaluate("() => scrollTo(0, 0)")
    page.wait_for_timeout(300)
    report.check(
        f"{path}: the paper waits while out of view", label(page) == before, label(page)
    )

    def blank_note(route: Route) -> None:
        """Serve the page with the newest paper's note removed.

        Args:
            route: The intercepted page request.
        """
        response = route.fetch()
        note = json.dumps(first["why"])
        # Padded to the same length, so the served Content-Length still holds.
        body = response.text().replace(note, '""'.ljust(len(note)))
        route.fulfill(response=response, body=body)

    page = page_for(path)
    page.route(f"**{path}", blank_note)
    page.reload()
    page.wait_for_timeout(1500)
    left_out = f" 1 of {len(read) - 1}:" in label(page)
    report.check(f"{path}: a paper without a note is left out", left_out, label(page))
    counts_elsewhere = page_for("/notes/").locator("#scene .score").count()
    report.check(
        "/notes/: no paper counts there", counts_elsewhere == 0, counts_elsewhere
    )

    page = page_for(path, "reduce")
    still = pixels(page, "#scene canvas")
    page.wait_for_timeout(1500)
    report.check(
        f"{path}: reduced motion holds still", still == pixels(page, "#scene canvas")
    )
    whole = page.eval_on_selector(
        "#scene canvas",
        """c => {
          const dpr = c.width / c.clientWidth;
          const left = (c.clientWidth / 2 + 60) * dpr;
          const data = c.getContext('2d').getImageData(left, 0, 300 * dpr, c.height - 140 * dpr).data;
          return data.filter((v, i) => i % 4 === 3 && v > 0).length / (data.length / 4);
        }""",
    )
    report.check(
        f"{path}: reduced motion shows the whole sheet", whole > 0.2, round(whole, 3)
    )
    report.check(
        f"{path}: reduced motion hover shows a title",
        find_mark(page, wanted["title"]) is not None,
    )

    page = page_for(path, size=SIZES["phone"])
    report.check(
        f"{path}: on a phone the sheet stays clear of the text",
        not drawn_over_text(page),
        drawn_over_text(page),
    )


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

    def open_page(
        path: str, motion: str = "no-preference", size: dict = SIZES["desktop"]
    ) -> Page:
        for context in browser.contexts:
            context.close()  # many animating tabs slow everything down
        page = browser.new_context(viewport=size, reduced_motion=motion).new_page()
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
    report.check("'Selected work' scrolls to the text", 30 <= top <= 100, round(top))

    # Blog: the series names under the book; Projects: one panel per project.
    for path, spot in [("/notes/", (0.62, 0.9)), ("/projects/", (0.62, 0.25))]:
        page = open_page(path, "reduce")
        box = page.locator("#scene canvas").bounding_box()
        found = False
        for dx in range(0, 320, 40):
            for dy in range(-30, 40, 8):
                page.mouse.click(
                    box["x"] + box["width"] * spot[0] + dx,
                    box["y"] + box["height"] * spot[1] + dy,
                )
                page.wait_for_timeout(120)
                if not page.url.endswith(path):
                    found = True
                    break
            if found:
                break
        report.check(f"{path}: clicking the header opens a page", found, page.url)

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

    paper_trail(open_page, report)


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
