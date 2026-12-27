"""Turn any video clip into the files the home page plays.

The clip can come from claude.ai, an AI video tool, Blender or one of the renderers in mockups/.
It should have a black background: the page blends black away. Needs ffmpeg. From the repo root::

    uv run --no-project python _design_lab/tools/encode_hero.py my-clip.mp4 --name aurora

Then set ``video: aurora`` in _data/hero.yml.
"""

import argparse
import json
import logging
import shutil
import subprocess
import sys
from pathlib import Path

LOG = logging.getLogger("encode_hero")
REPO = Path(__file__).resolve().parents[2]
COLOUR_TAGS = [
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-colorspace",
    "bt709",
    "-color_range",
    "tv",
]
# file name, width, height, pixel format, codec settings. Profiles and levels match the
# `type="..."` strings in _includes/hero/head.liquid: change both together.
OUTPUTS = [
    (
        "loop-1440.av1.webm",
        1440,
        1080,
        "yuv420p10le",
        ["libsvtav1", "-preset", "4", "-crf", "30"],
    ),
    (
        "loop-960.av1.mp4",
        960,
        720,
        "yuv420p",
        ["libsvtav1", "-preset", "4", "-crf", "33"],
    ),
    (
        "loop-1440.h264.mp4",
        1440,
        1080,
        "yuv420p",
        [
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "23",
            "-profile:v",
            "high",
            "-level",
            "4.0",
        ]
        + ["-maxrate", "12M", "-bufsize", "16M"],
    ),
    (
        "loop-960.h264.mp4",
        960,
        720,
        "yuv420p",
        [
            "libx264",
            "-preset",
            "slow",
            "-crf",
            "24",
            "-profile:v",
            "high",
            "-level",
            "3.1",
        ],
    ),
]


def probe(source: Path) -> float:
    """Read the length of a clip.

    Args:
        source: Video file.

    Returns:
        Duration in seconds.
    """
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(source),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(json.loads(result.stdout)["format"]["duration"])


def master_filter(duration: float, args: argparse.Namespace) -> str:
    """Build the ffmpeg filter that shapes the clip before encoding.

    Args:
        duration: Length of the source in seconds.
        args: Command-line options.

    Returns:
        A filter graph ending in the output ``[out]``.
    """
    fit = (
        "scale=1440:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1440:1080"
        if args.crop
        else "scale=1440:1080:force_original_aspect_ratio=decrease:flags=lanczos,"
        "pad=1440:1080:(ow-iw)/2:(oh-ih)/2:black"
    )
    steps = [f"fps={args.fps}", "format=rgb24"]
    if args.black_point:
        level = args.black_point
        steps.append(f"colorlevels=rimin={level}:gimin={level}:bimin={level}")
    steps += [fit, "setsar=1"]
    graph = f"[0:v]{','.join(steps)}"
    fade = args.crossfade
    if not fade:
        return f"{graph}[out]"
    if duration <= 2 * fade:
        sys.exit(f"--crossfade {fade} needs a clip longer than {2 * fade} seconds")
    # The end dissolves into the opening seconds, and playback starts just after them.
    return (
        f"{graph},split[a][b];"
        f"[a]trim=start={fade},setpts=PTS-STARTPTS[main];"
        f"[b]trim=end={fade},setpts=PTS-STARTPTS[opening];"
        f"[main][opening]xfade=transition=fade:duration={fade}:offset={duration - 2 * fade:.3f}[out]"
    )


def border_level(source: Path) -> float:
    """Measure how bright the outer edge of the first frame is.

    Args:
        source: Video file of 1440x1080.

    Returns:
        Mean grey level of a 16-pixel border, 0 (black) to 255.
    """
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(source), "-frames:v", "1"]
        + [
            "-vf",
            "scale=in_color_matrix=bt709:out_range=full,format=gray",
            "-f",
            "rawvideo",
            "-",
        ],
        check=True,
        capture_output=True,
    ).stdout
    width, height, edge = 1440, 1080, 16
    border: list[int] = []
    for y in range(height):
        row = raw[y * width : (y + 1) * width]
        border.extend(
            row if y < edge or y >= height - edge else row[:edge] + row[-edge:]
        )
    return sum(border) / len(border)


def main() -> None:
    """Make the master, the four videos and the poster."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="the clip to use")
    parser.add_argument(
        "--name", required=True, help="folder under assets/video/, e.g. aurora"
    )
    parser.add_argument(
        "--crossfade",
        type=float,
        default=0.0,
        help="seconds to dissolve so the loop has no jump",
    )
    parser.add_argument(
        "--black-point",
        type=float,
        default=0.0,
        help="force near-black to black, e.g. 0.05",
    )
    parser.add_argument(
        "--crop",
        action="store_true",
        help="fill 4:3 by cutting the sides (default: add black bars)",
    )
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument(
        "--out", type=Path, help="write somewhere else than assets/video/<name>"
    )
    args = parser.parse_args()
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"{tool} not found: install ffmpeg")
    if not args.source.is_file():
        sys.exit(f"No such file: {args.source}")
    out = args.out or REPO / "assets/video" / args.name
    out.mkdir(parents=True, exist_ok=True)
    master = out / "master.mkv"
    ffmpeg = ["ffmpeg", "-y", "-v", "error"]
    subprocess.run(
        [
            *ffmpeg,
            "-i",
            str(args.source),
            "-filter_complex",
            master_filter(probe(args.source), args),
        ]
        + ["-map", "[out]", "-an", "-c:v", "ffv1", str(master)],
        check=True,
    )
    for name, width, height, pixels, codec in OUTPUTS:
        scale = f"scale={width}:{height}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format={pixels}"
        target = out / name
        subprocess.run(
            [*ffmpeg, "-i", str(master), "-vf", scale, "-c:v", *codec, *COLOUR_TAGS]
            + ["-an", "-movflags", "+faststart", str(target)],
            check=True,
        )
        size = target.stat().st_size / 1e6
        LOG.info(
            "%-20s %5.2f MB%s",
            name,
            size,
            "  (large: try a shorter clip)" if size > 5 else "",
        )
    subprocess.run(
        [
            *ffmpeg,
            "-i",
            str(master),
            "-frames:v",
            "1",
            "-c:v",
            "libwebp",
            "-quality",
            "84",
            str(out / "poster.webp"),
        ],
        check=True,
    )
    master.unlink()
    level = border_level(out / "loop-1440.h264.mp4")
    if level > 3:
        LOG.warning(
            "The edges are not black (level %.1f of 255): the page will show a box. Try --black-point.",
            level,
        )
    LOG.info(
        "Wrote %s (%.1f s). Now set `video: %s` in _data/hero.yml.",
        out,
        probe(out / "loop-1440.h264.mp4"),
        args.name,
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    main()
