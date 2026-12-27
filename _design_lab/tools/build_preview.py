"""Build the site into _site the way GitHub does, so it can be previewed before publishing.

Needs Ruby with the site's gems (``bundle``), Node (``npx``) and, for the notebook plugin,
``jupyter``. From the repository root::

    uv run --no-project --with jupyter-core --with nbconvert --with pillow python _design_lab/tools/build_preview.py

Pass ``--ruby <bin folder>`` for a Ruby that is not on PATH (see PLAYBOOK.md, "Build tools").
"""

import argparse
import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

LOG = logging.getLogger("build_preview")
REPO = Path(__file__).resolve().parents[2]
WIDTHS = (480, 800, 1400)  # keep in step with `imagemagick.widths` in _config.yml
FORMATS = {".jpg", ".jpeg", ".png", ".tiff", ".gif"}


def run(command: list[str], env: dict[str, str]) -> None:
    """Run a build step from the repository root.

    Args:
        command: Program and arguments; the program is looked up on the PATH in ``env``.
        env: Environment for the step.

    Raises:
        SystemExit: If the program is missing or fails.
    """
    program = shutil.which(command[0], path=env["PATH"])
    if not program:
        sys.exit(f"{command[0]} not found. See _design_lab/PLAYBOOK.md, 'Build tools'.")
    LOG.info("$ %s", " ".join(command))
    result = subprocess.run([program, *command[1:]], cwd=REPO, env=env, check=False)
    if result.returncode:
        sys.exit(f"{command[0]} failed with exit code {result.returncode}")


def webp_variants(site: Path) -> int:
    """Make the resized .webp copies that ImageMagick makes on GitHub.

    Without them the preview shows broken project thumbnails that the live site does not have.

    Args:
        site: Built site folder.

    Returns:
        Number of files written.
    """
    written = 0
    for source in (REPO / "assets/img").rglob("*"):
        if source.suffix.lower() not in FORMATS:
            continue
        target = site / source.relative_to(REPO)
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as opened:
            image = ImageOps.exif_transpose(opened)
            if image.mode not in ("RGB", "RGBA"):
                image = image.convert("RGBA")
            for width in WIDTHS:
                size = (width, round(image.height * width / image.width))
                image.resize(size, Image.LANCZOS).save(
                    target.with_name(f"{source.stem}-{width}.webp"), quality=85
                )
                written += 1
    return written


def main() -> None:
    """Build, strip unused CSS and add the image variants."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--ruby", type=Path, help="bin folder of a Ruby install that is not on PATH"
    )
    args = parser.parse_args()
    env = dict(os.environ, JEKYLL_ENV="production")
    if args.ruby:
        env["PATH"] = f"{args.ruby}{os.pathsep}{env['PATH']}"
    run(
        [
            "bundle",
            "exec",
            "jekyll",
            "build",
            "--config",
            "_config.yml,_design_lab/tools/local.yml",
        ],
        env,
    )
    run(["npx", "--yes", "purgecss", "-c", "purgecss.config.js"], env)
    if not shutil.which("magick"):
        LOG.info(
            "made %d .webp copies (ImageMagick not installed)",
            webp_variants(REPO / "_site"),
        )
    LOG.info(
        "Built. Open _design_lab/preview.cmd (laptop) or preview_phone.cmd (phone)."
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
