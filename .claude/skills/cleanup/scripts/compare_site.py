"""Compare two builds of the site, and check the second one for broken internal links.

From the repository root::

    uv run --no-project python .claude/skills/cleanup/scripts/compare_site.py BEFORE AFTER

Cache-busting hashes and build timestamps are ignored. It exits with 1 if AFTER has an internal link
that BEFORE did not have broken, or, with ``--approved``, if a file disappeared that is not listed.
"""

import argparse
import difflib
import fnmatch
import logging
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

LOG = logging.getLogger("compare_site")
TEXT = {".html", ".css", ".js", ".xml", ".json", ".txt", ".md", ".svg", ".bib", ".yml"}
OWN_HOSTS = {"localhost:4000", "smasoudrezvani.github.io"}
# Parts that differ between two builds of the same source.
NOISE = [
    re.compile(r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"),  # tab ids
    re.compile(r"jekyll-jupyter-notebook[\w-]+"),  # temporary file names
    re.compile(r"\?(?:v=)?[0-9a-f]{32}"),
    re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})"),
    re.compile(
        r"(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun), \d{2} [A-Z][a-z]{2} \d{4} [\d:]{8} \S+"
    ),
]
ATTRIBUTE = re.compile(
    r"""(?<![\w-])(?:href|src|poster|data-src)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))""",
    re.IGNORECASE,
)
SRCSET = re.compile(
    r"""(?<![\w-])srcset\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.IGNORECASE
)
DESCRIPTOR = re.compile(r"[\d.]+[wx]")
CSS_URL = re.compile(r"""url\(\s*["']?([^)"']+?)["']?\s*\)""")


def files(root: Path) -> dict[str, Path]:
    """List the files of a build.

    Args:
        root: Built site folder.

    Returns:
        Path relative to the folder, with forward slashes, to the file.
    """
    return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}


def content(path: Path) -> bytes:
    """Read a file with the build noise removed.

    Args:
        path: File in a build.

    Returns:
        Its bytes; text files have hashes and timestamps stripped.
    """
    data = path.read_bytes()
    if path.suffix.lower() not in TEXT:
        return data
    text = data.decode("utf-8", errors="replace")
    for pattern in NOISE:
        text = pattern.sub("", text)
    return text.encode("utf-8")


def pieces(data: bytes) -> list[str]:
    """Split minified text into short lines, so a difference can be read.

    Args:
        data: File content.

    Returns:
        Lines.
    """
    return re.sub(r"(?<=[>;{}])", "\n", data.decode("utf-8", "replace")).splitlines()


def difference(before: bytes, after: bytes) -> list[str]:
    """Return the lines that differ.

    Args:
        before: Old content.
        after: New content.

    Returns:
        Lines starting with ``-`` or ``+``.
    """
    lines = difflib.unified_diff(pieces(before), pieces(after), lineterm="", n=0)
    return [
        line
        for line in lines
        if line[:1] in "+-" and line[:3] not in ("+++", "---") and line[1:].strip()
    ]


def target(link: str, page: str) -> str | None:
    """Turn a link into a path inside the build.

    Args:
        link: Value of an href, src or url().
        page: Path of the file that holds the link.

    Returns:
        Path relative to the build, or None for a link that leaves the site.
    """
    link = link.strip()
    if not link or "{" in link or "'" in link:
        return None
    parts = urlsplit(link)
    if parts.scheme not in ("", "http", "https"):
        return None
    if parts.netloc and parts.netloc not in OWN_HOSTS:
        return None
    path = unquote(parts.path)
    if not path:
        return "" if parts.netloc else None
    if not path.startswith("/"):
        path = f"/{Path(page).parent.as_posix()}/{path}"
    out: list[str] = []
    for step in path.split("/"):
        if step == "..":
            del out[-1:]
        elif step not in ("", "."):
            out.append(step)
    return "/".join(out)


def links(path: Path) -> list[str]:
    """Collect the links in an HTML or CSS file.

    Args:
        path: File in a build.

    Returns:
        Raw link values.
    """
    text = path.read_text(encoding="utf-8", errors="replace")
    found = CSS_URL.findall(text)
    if path.suffix.lower() == ".html":
        found += ["".join(groups) for groups in ATTRIBUTE.findall(text)]
        for groups in SRCSET.findall(text):
            # Split on spaces, not commas: an inline data: image has commas of its own.
            found += [
                token.rstrip(",")
                for token in re.split(r"\s+|(?<=[wx]),", "".join(groups))
                if not DESCRIPTOR.fullmatch(token)
            ]
    return found


def broken(build: dict[str, Path]) -> set[tuple[str, str]]:
    """Find internal links that point to no file.

    Args:
        build: Files of a build.

    Returns:
        Pairs of the linking file and the missing path.
    """
    missing: set[tuple[str, str]] = set()
    for name, path in build.items():
        if path.suffix.lower() not in (".html", ".css"):
            continue
        for link in links(path):
            to = target(link, name)
            if to is None:
                continue
            index = f"{to}/index.html" if to else "index.html"
            if not {to, index, f"{to}.html"} & build.keys():
                missing.add((name, to))
    return missing


def megabytes(build: dict[str, Path]) -> float:
    """Size of a build.

    Args:
        build: Files of a build.

    Returns:
        Megabytes.
    """
    return sum(p.stat().st_size for p in build.values()) / 1048576


def main(argv: list[str] | None = None) -> int:
    """Compare two builds and report.

    Args:
        argv: Command line arguments, without the program name.

    Returns:
        Exit code.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument(
        "--approved",
        type=Path,
        help="file of glob patterns, one a line, for files allowed to disappear",
    )
    parser.add_argument(
        "--lines", type=int, default=6, help="differing lines shown per file"
    )
    args = parser.parse_args(argv)
    for folder in (args.before, args.after):
        if not (folder / "index.html").is_file():
            parser.error(f"{folder} is not a built site: it has no index.html")

    before, after = files(args.before), files(args.after)
    removed = sorted(before.keys() - after.keys())
    added = sorted(after.keys() - before.keys())
    changed = {}
    for name in sorted(before.keys() & after.keys()):
        old, new = content(before[name]), content(after[name])
        if old != new:
            changed[name] = difference(old, new) if before[name].suffix in TEXT else []

    LOG.info(
        "Files: %d -> %d. Size: %.1f MB -> %.1f MB.",
        len(before),
        len(after),
        megabytes(before),
        megabytes(after),
    )
    LOG.info("\nRemoved (%d)", len(removed))
    for name in removed:
        LOG.info("  %s (%.0f KB)", name, before[name].stat().st_size / 1024)
    LOG.info("\nAdded (%d)", len(added))
    for name in added:
        LOG.info("  %s", name)
    LOG.info("\nChanged (%d)", len(changed))
    for name, lines in changed.items():
        LOG.info("  %s (%d differing lines)", name, len(lines))
        for line in lines[: args.lines]:
            LOG.info("      %s", line[:160])

    new_broken = sorted(broken(after) - broken(before))
    LOG.info("\nNewly broken internal links (%d)", len(new_broken))
    for page, to in new_broken:
        LOG.info("  %s -> /%s", page, to)

    unexpected: list[str] = []
    if args.approved:
        patterns = [
            line.strip()
            for line in args.approved.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        unexpected = [
            n for n in removed if not any(fnmatch.fnmatch(n, p) for p in patterns)
        ]
        LOG.info("\nRemoved but not approved (%d)", len(unexpected))
        for name in unexpected:
            LOG.info("  %s", name)
    return 1 if new_broken or unexpected else 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout)
    sys.exit(main())
