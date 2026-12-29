"""Tests for compare_site.py, on small made-up builds."""

import logging
from pathlib import Path

import pytest
from compare_site import broken, files, main, target

PAGE = "<a href=/about/>About</a><img src='img/a.png'>"


def build(root: Path, extra: dict[str, str | bytes] | None = None) -> Path:
    """Write a small site.

    Args:
        root: Folder to create.
        extra: Files to add or replace.

    Returns:
        The folder.
    """
    contents = {
        "index.html": PAGE,
        "about/index.html": "<p>me</p>",
        "img/a.png": "png",
        **(extra or {}),
    }
    for name, text in contents.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
    return root


def run(
    tmp_path: Path,
    before: dict[str, str] | None,
    after: dict[str, str] | None,
    caplog: pytest.LogCaptureFixture,
    *options: str,
    drop: tuple[str, ...] = (),
) -> tuple[int, str]:
    """Build two sites and compare them.

    Args:
        tmp_path: Scratch folder.
        before: Extra files of the old site.
        after: Extra files of the new site.
        caplog: Log capture.
        options: Extra command line options.
        drop: Files to delete from the new site.

    Returns:
        Exit code and report.
    """
    old = build(tmp_path / "old", before)
    new = build(tmp_path / "new", after)
    for name in drop:
        (new / name).unlink()
    with caplog.at_level(logging.INFO, logger="compare_site"):
        code = main([str(old), str(new), *options])
    return code, caplog.text


def test_identical(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Nothing to report."""
    code, report = run(tmp_path, None, None, caplog)
    assert code == 0
    assert "Removed (0)" in report and "Changed (0)" in report


@pytest.mark.parametrize(
    ("old", "new"),
    [
        (f"a.css?v={'0' * 32}", f"a.css?v={'f' * 32}"),
        (
            "id=7bfb677d-0a89-4514-99dc-cd05a9136f2b",
            "id=da2b8e35-68ea-4582-8890-753c9ba5d193",
        ),
        (
            "<title>jekyll-jupyter-notebook20261229-11612-txzkdx</title>",
            "<title>jekyll-jupyter-notebook20261229-14656-mj8ilr</title>",
        ),
        ("<updated>2026-12-28T10:00:00+01:00", "<updated>2026-12-29T11:30:00+01:00"),
        ("Mon, 28 Dec 2026 10:00:00 +0100", "Tue, 29 Dec 2026 11:30:00 +0100"),
    ],
)
def test_noise_is_ignored(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, old: str, new: str
) -> None:
    """Cache hashes and timestamps do not count as changes."""
    _, report = run(tmp_path, {"feed.xml": old}, {"feed.xml": new}, caplog)
    assert "Changed (0)" in report


def test_real_change_is_shown(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """A changed sentence in a minified page is reported with its text."""
    _, report = run(
        tmp_path, {"b.html": "<p>old</p>"}, {"b.html": "<p>new</p>"}, caplog
    )
    assert "Changed (1)" in report
    assert "-old</p>" in report and "+new</p>" in report


def test_removed_unused_file(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Removing a file nobody links to is listed but is not a failure."""
    code, report = run(
        tmp_path, {"x.mp4": "v"}, {"x.mp4": "v"}, caplog, drop=("x.mp4",)
    )
    assert code == 0
    assert "Removed (1)" in report and "x.mp4" in report


@pytest.mark.parametrize(
    "holder",
    [
        ("p.html", '<a href="/gone.pdf">x</a>'),
        ("p.html", "<a href=/gone.pdf>x</a>"),
        ("p.html", "<video poster='gone.pdf'></video>"),
        ("p.html", '<img srcset="img/a.png 480w, gone.pdf 800w">'),
        ("p.html", '<a href="https://smasoudrezvani.github.io/gone.pdf">x</a>'),
        ("p.html", '<a href="http://localhost:4000/gone.pdf?v=1#top">x</a>'),
        ("css/s.css", "a { background: url('../gone.pdf') }"),
    ],
)
def test_broken_link_fails(
    tmp_path: Path, caplog: pytest.LogCaptureFixture, holder: tuple[str, str]
) -> None:
    """Each way of pointing at a deleted file is noticed."""
    extra = {"gone.pdf": "pdf", holder[0]: holder[1]}
    code, report = run(tmp_path, extra, extra, caplog, drop=("gone.pdf",))
    assert code == 1
    assert "Newly broken internal links (1)" in report
    assert "-> /gone.pdf" in report


def test_old_breakage_is_not_blamed(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A link already broken before does not fail the run."""
    extra = {"p.html": "<a href=/never-there>x</a>"}
    code, _ = run(tmp_path, extra, extra, caplog)
    assert code == 0


def test_approved(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Only removals on the list pass."""
    listed = tmp_path / "approved.txt"
    listed.write_text("# videos\n*.mp4\n", encoding="utf-8")
    extra = {"x.mp4": "v", "y.zip": "z"}
    code, report = run(
        tmp_path,
        extra,
        extra,
        caplog,
        "--approved",
        str(listed),
        drop=("x.mp4", "y.zip"),
    )
    assert code == 1
    assert "Removed but not approved (1)" in report
    assert "y.zip" in report.split("not approved")[1]


def test_not_a_site(tmp_path: Path) -> None:
    """An empty folder is refused, so a failed build cannot look like a clean one."""
    with pytest.raises(SystemExit):
        main([str(build(tmp_path / "old")), str(tmp_path / "empty")])


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        ("https://example.com/a", None),
        ("mailto:a@b.c", None),
        ("data:image/png;base64,AA", None),
        ("#top", None),
        ("{{ url }}", None),
        ("a%20b.png", "blog/a b.png"),
        ("../x.png", "x.png"),
        ("/", ""),
    ],
)
def test_target(link: str, expected: str | None) -> None:
    """Links resolve inside the site, or are left alone."""
    assert target(link, "blog/index.html") == expected


def test_binary_change(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """Binary files are compared byte for byte, not as text."""
    _, report = run(tmp_path, {"i.png": b"\xff"}, {"i.png": b"\xfe"}, caplog)
    assert "Changed (1)" in report


def test_links_that_resolve(tmp_path: Path) -> None:
    """Folders, pretty URLs, file lists and inline images are all found or left alone."""
    page = (
        "<a href=/about/>1</a><a href=/about>2</a><a href=/post>3</a><a href=/>4</a>"
        '<img srcset="data:image/png;base64,AAAA 1x, img/a.png 2x">'
        '<img srcset="img/a.png 480w,img/a.png 1.5x">'
        '<img srcset="img/a.png, img/a.png 2x">'
    )
    site = build(tmp_path / "site", {"p.html": page, "post.html": "x"})
    assert broken(files(site)) == set()
