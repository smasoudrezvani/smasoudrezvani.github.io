"""Check formatting exactly as GitHub does: newest Prettier, on a copy with Linux line endings.

The workflow installs the latest Prettier on every run, so the version in package.json can pass
while GitHub fails. This needs Node and leaves package.json alone. From the repository root::

    uv run --no-project python _design_lab/tools/check_format.py          # report
    uv run --no-project python _design_lab/tools/check_format.py --fix    # and correct the files
"""

import argparse
import logging
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LOG = logging.getLogger("check_format")
REPO = Path(__file__).resolve().parents[2]
TEXT = {".scss", ".css", ".js", ".liquid", ".md", ".yml", ".yaml", ".json", ".html"}


def main() -> None:
    """Copy the repository, run Prettier on the copy and report or copy fixes back."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--fix", action="store_true", help="write the formatted files back"
    )
    args = parser.parse_args()
    work = Path(tempfile.gettempdir()) / "prettier-check"
    copy = work / "repo"
    if copy.exists():
        shutil.rmtree(copy)
    listed = subprocess.run(
        ["git", "-C", str(REPO), "ls-files", "-z", "-co", "--exclude-standard"],
        check=True,
        capture_output=True,
    )
    for name in filter(None, listed.stdout.decode("utf-8").split("\0")):
        source, target = REPO / name, copy / name
        if not source.is_file() or (
            source.suffix not in TEXT and not source.name.startswith(".prettier")
        ):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))

    npm = shutil.which("npm")
    if not npm:
        sys.exit("npm not found: install Node.js")
    (work / "package.json").write_text('{"private": true}\n', encoding="utf-8")
    subprocess.run(
        [
            npm,
            "install",
            "--no-audit",
            "--no-fund",
            "prettier@latest",
            "@shopify/prettier-plugin-liquid@latest",
        ],
        cwd=work,
        check=True,
        capture_output=True,
    )
    prettier = shutil.which("prettier", path=str(work / "node_modules/.bin"))
    result = subprocess.run(
        [prettier, ".", "--list-different"],
        cwd=copy,
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode > 1:
        sys.exit(result.stderr[:3000])
    failing = [
        line.strip().replace("\\", "/")
        for line in result.stdout.splitlines()
        if line.strip()
    ]
    if not failing:
        LOG.info("Formatting is fine.")
        return
    LOG.info("Would fail on GitHub:\n  %s", "\n  ".join(failing))
    if not args.fix:
        sys.exit(1)
    subprocess.run(
        [prettier, *failing, "--write"], cwd=copy, check=True, capture_output=True
    )
    for name in failing:
        target = REPO / name
        data = (copy / name).read_bytes()
        target.write_bytes(
            data.replace(b"\n", b"\r\n") if b"\r\n" in target.read_bytes() else data
        )
    LOG.info("Fixed. Read the changes with: git diff")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
