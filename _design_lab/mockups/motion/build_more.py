"""Build the second round: bolder map and optimiser heroes, plus per-page backgrounds.

Run with ``uv run --no-project --with pyyaml python build_more.py``. It also
rebuilds the first round and writes one gallery for the shortlist.
"""

import logging
from collections import Counter
from typing import Any

import build_motion as base

LOG = logging.getLogger(__name__)

CSS = """
.hero:has(.full) { padding: 0; }
.full { position: relative; height: 660px; overflow: hidden; }
.full canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; touch-action: pan-y; }
.scrim { position: absolute; inset: 0; pointer-events: none; background: linear-gradient(90deg,
  var(--banner) 14%, color-mix(in srgb, var(--banner) 75%, transparent) 30%, transparent 48%); }
.over { position: relative; max-width: 1140px; height: 100%; margin: 0 auto; padding: 0 24px; display: flex;
  flex-direction: column; justify-content: center; align-items: flex-start; pointer-events: none; }
.over > * { max-width: 390px; }
.over a, .over button { pointer-events: auto; }
.over h1 { font-size: clamp(34px, 4.4vw, 52px); line-height: 1.1; margin: 0 0 6px; }
.over .sub { color: var(--soft); margin: 0 0 14px; }
.btn { background: var(--banner); border: 1px solid var(--line); border-radius: 6px; padding: 3px 16px; }
.btn:hover, .btn[aria-pressed="true"] { border-color: var(--acc); }
.row { display: flex; flex-wrap: wrap; gap: 8px; }
.score { display: flex; flex-wrap: wrap; gap: 6px 20px; margin: 0 0 12px; }
.score i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; }
.tip { position: absolute; z-index: 3; transform: translateX(-50%); max-width: 260px; padding: 4px 10px;
  border-radius: 6px; background: var(--bg); border: 1px solid var(--line); font-size: 14px; line-height: 1.4;
  pointer-events: none; }
.sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
@media (max-width: 760px) {
  .full { height: 700px; }
  .scrim { background: linear-gradient(180deg, var(--banner) 34%, transparent 52%); }
  .over { justify-content: flex-start; padding: 18px 18px 0; }
  .over > * { max-width: none; }
  .over .cap { font-size: 13px; line-height: 1.5; }
}
"""

ASSEMBLE_CSS = """
#assemble .over { justify-content: flex-end; align-items: center; text-align: center; padding-bottom: 18px; }
#assemble .over > * { max-width: 46em; }
#assemble .over .cap { margin-top: 6px; }
"""

PAGES_CSS = """
#pages .over ul { padding-left: 18px; margin: 0 0 12px; font-size: 15px; line-height: 1.5; }
@media (max-width: 760px) { #pages .over ul { display: none; } }
"""


HEAD_CSS = """
.hero:has(.headhero) { padding: 0; border: 0; background: none; }
.headhero { position: relative; height: calc(100vh - 56px); min-height: 580px; max-height: 1000px; overflow: hidden;
  color: #e8f1f6; background: radial-gradient(52% 72% at 36% 48%, #0a1733 0%, #04060e 72%); }
.box { --w: min(calc((100vh - 56px) * 4 / 3), 72vw, 1333px); position: absolute; width: var(--w); aspect-ratio: 4 / 3;
  left: max(0px, calc(50vw - 900px)); top: calc(50% - var(--w) * 3 / 8); }
.art video { display: block; width: 100%; height: 100%; object-fit: cover; mix-blend-mode: screen; }
.flow { pointer-events: none; }
.chip { position: absolute; top: var(--y); left: 47%; translate: -100% 0; pointer-events: auto; white-space: nowrap; opacity: 0;
  font-size: 13.5px; line-height: 1.5; color: #cdf6f4; text-decoration: none; padding: 2px 12px 3px 10px;
  border: 1px solid #63e6d84d; border-radius: 999px; background: #040e1ac2; animation: drift 21s linear var(--d) infinite; }
.chip::before { content: ""; display: inline-block; width: 6px; height: 6px; margin-right: 7px; vertical-align: 1px;
  border-radius: 50%; background: #63e6d8; box-shadow: 0 0 8px #63e6d8; }
.chip:hover, .chip:focus-visible { border-color: #63e6d8; color: #fff; opacity: 1 !important; animation-play-state: paused; }
.paused .chip { animation-play-state: paused; }
@keyframes drift { 0% { left: 47%; opacity: 0; } 12% { opacity: 1; } 74% { opacity: 0.85; } 100% { left: 19%; opacity: 0; } }
.say { position: absolute; top: 50%; translate: 0 -50%; width: min(410px, 34vw);
  right: max(24px, calc(50vw - 690px)); }
.say .row { display: flex; flex-wrap: wrap; gap: 10px; }
.say h1 { font-size: clamp(36px, 4.6vw, 58px); line-height: 1.08; margin: 0 0 8px; }
.hello { margin: 0 0 6px; font-size: 14px; letter-spacing: 0.18em; text-transform: uppercase; color: #7fe6e0; }
.role { margin: 0 0 14px; font-size: 21px; color: #8fd0ff; }
.say .row a { border: 1px solid #8cdceb59; border-radius: 999px; padding: 4px 18px; color: inherit; text-decoration: none; }
.say .row a:hover { border-color: #63e6d8; }
.say .row a.go { background: #63e6d8; border-color: transparent; color: #04121a; font-weight: 600; }
.pause { position: absolute; right: 16px; bottom: 14px; font-size: 13px; padding: 2px 12px; border-radius: 6px;
  background: none; border: 1px solid #8cdceb40; color: #9fbccc; }

/* Light theme: the same video inverted into ink on paper. */
[data-theme="light"] .headhero { color: #14202b; background: radial-gradient(52% 72% at 36% 48%, #e7f1fb 0%, #fbfdff 72%); }
[data-theme="light"] .art video { filter: invert(1) hue-rotate(180deg); mix-blend-mode: multiply; }
[data-theme="light"] .chip { color: #07444f; background: #ffffffe0; border-color: #0b6e8259; }
[data-theme="light"] .chip:hover { color: #000; border-color: #0b6e82; }
[data-theme="light"] .hello { color: #0b6e82; }
[data-theme="light"] .role { color: #1d5fa8; }
[data-theme="light"] .say .row a { border-color: #0b6e8259; }
[data-theme="light"] .say .row a.go { background: #0b6e82; color: #fff; }
[data-theme="light"] .pause { color: #4a6272; border-color: #0b6e8240; }

@media (max-width: 800px) {
  .headhero { display: flex; flex-direction: column; height: auto; max-height: none; min-height: 0; padding-bottom: 56px; }
  .art.box { position: relative; flex: none; top: 0; left: -28%; width: 130%; }
  .flow.box { position: static; width: auto; aspect-ratio: auto; display: flex; flex-wrap: wrap; gap: 8px; padding: 18px 20px 0; }
  .chip { position: static; translate: none; opacity: 1; animation: none; }
  .flow.box { order: 3; }
  .say { position: static; translate: none; width: auto; padding: 0 20px; margin-top: -12px; }
}
@media (prefers-reduced-motion: reduce) {
  .chip { left: var(--x); opacity: 1; }
}
"""


def hero_head() -> str:
    """Return the home-page hero: the particle-head video with the site's topics flowing out of it."""
    topics = [  # label, link, lane (% of height), resting position when motion is off
        ("Learning-to-Rank", f"{base.LIVE}/projects/8_news_recsys/", 17, 30),
        ("Muon optimizer", f"{base.LIVE}/notes/ml-papers/", 59, 40),
        ("LLM fine-tuning", f"{base.LIVE}/projects/9_llm_triage/", 31, 44),
        ("Reinforcement learning", f"{base.LIVE}/notes/reinforcement-learning/", 72, 30),
        ("Production RAG", f"{base.LIVE}/cv/", 45, 25),
        ("Game theory", f"{base.LIVE}/notes/game-theory/", 24, 46),
        ("Data systems", f"{base.LIVE}/notes/ddia/", 66, 45),
        ("Fraud detection", base.DOI, 38, 34),
        ("Reading list", f"{base.LIVE}/reading-list/", 80, 39),
    ]
    step = 21 / len(topics)
    chips = "".join(
        f'<a class="chip" href="{url}" style="--y:{y}%;--x:{x}%;--d:-{i * step:.2f}s">{text}</a>'
        for i, (text, url, y, x) in enumerate(topics)
    )
    sizes = (
        (960, "av01.0.05M.08", "avc1.64001f", ' media="(max-width: 800px)"'),
        (1440, "av01.0.08M.08", "avc1.640028", ""),
    )
    sources = "".join(
        f'<source src="head/out/head-{width}.{name}.mp4" type=\'video/mp4; codecs="{codec}"\'{media}>'
        for width, av1, h264, media in sizes
        for name, codec in (("av1", av1), ("h264", h264))
    )
    return f"""<div class="headhero">
<div class="art box"><video muted loop playsinline preload="auto" poster="head/out/poster.webp"
aria-label="A head made of glowing particles, turning slowly">{sources}</video></div>
<nav class="flow box" aria-label="Topics on this site">{chips}</nav>
<div class="say"><p class="hello">Hello, I am</p><h1>Masoud Rezvani</h1><p class="role">ML Engineer | Data Scientist</p>
<p>5+ years in data, about 3 of them deploying and operating production ML systems. MSc in Data Science from the
University of Amsterdam. Currently AI Engineer Intern at Talk360.</p>
<div class="row"><a class="go" href="#building">What I'm building</a><a href="{base.LIVE}/cv/">CV</a>
<a href="https://github.com/smasoudrezvani">GitHub</a></div></div>
<button type="button" class="pause">Pause motion</button></div>"""


def intro(sub: str) -> str:
    """Return the name block laid over a full-width background."""
    return f'<h1>Masoud Rezvani</h1><p class="sub">ML Engineer | Data Scientist. {sub}</p>'


def hero_orbit() -> str:
    """Return the rotating 3-D constellation hero."""
    return f"""<div class="full" id="orbit"><canvas aria-label="Rotating map of everything on this site"></canvas>
<div class="scrim"></div><div class="over">{intro("Everything on this site, in one constellation.")}
<p class="cap">Drag to turn it. Hover a dot to read it, click to open. Orange: projects. Blue: notes. Violet: reading list. Green: publications.</p></div>
<div class="tip" hidden></div></div>"""


def hero_assemble() -> str:
    """Return the hero where dots spell the name and then become the map."""
    return """<div class="full" id="assemble"><canvas aria-label="Dots that spell Masoud Rezvani, then form a map of the site"></canvas>
<div class="over"><h1 class="sr">Masoud Rezvani</h1><p class="sub">ML Engineer | Data Scientist</p>
<div class="row"><button type="button" class="btn" data-mode="name" aria-pressed="true">Name</button>
<button type="button" class="btn" data-mode="map" aria-pressed="false">Map</button></div>
<p class="cap">Move through the dots. In the map, hover to read and click to open.</p></div><div class="tip" hidden></div></div>"""


TOY = (
    "A two-weight toy, not a benchmark: the weights form a 1&times;2 matrix, "
    "where Muon's step is the normalised momentum."
)
SCORE = (
    '<div class="score"><span><i style="background:var(--acc)"></i>Muon <code class="muon">0</code></span>'
    '<span><i style="background:var(--ink)"></i>AdamW <code class="adam">0</code></span></div>'
    '<div class="row"><button type="button" class="btn replay">Replay</button></div>'
)


def hero_flow() -> str:
    """Return the full-width gradient-flow hero."""
    return f"""<div class="full" id="flow"><canvas class="trail"></canvas><canvas class="paths" aria-label="Streams flowing down a loss surface, with AdamW and Muon racing"></canvas>
<div class="scrim"></div><div class="over">{intro("My MSc thesis studied the Muon optimizer.")}{SCORE}
<p class="cap">Each stream is a starting point sliding downhill. Click to drop Muon and AdamW there. {TOY}</p></div></div>"""


def hero_terrain() -> str:
    """Return the 3-D loss landscape hero."""
    return f"""<div class="full" id="terrain"><canvas aria-label="Three-dimensional loss surface with AdamW and Muon rolling down it"></canvas>
<div class="scrim"></div><div class="over">{intro("My MSc thesis studied the Muon optimizer.")}{SCORE}
<p class="cap">Click the surface to drop both there, drag to turn it. Height is the square root of the loss. {TOY}</p></div></div>"""


def hero_pages() -> str:
    """Return the sampler that switches between page-specific backgrounds."""
    tabs = "".join(
        f'<button type="button" class="btn" data-scene="{k}">{t}</button>'
        for k, t in [("rl", "RL notes"), ("game", "Game theory"), ("ddia", "Data systems"), ("reading", "Reading list")]
    )
    return f"""<div class="full" id="pages"><canvas></canvas><div class="scrim"></div>
<div class="over"><h1></h1><p class="sub"></p><ul></ul><div class="row">{tabs}</div><p class="cap how"></p></div>
<div class="tip" hidden></div></div>"""


def scenes(data: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Describe each sample page using its real titles.

    Args:
        data: Site content from :func:`build_motion.load`.

    Returns:
        Heading, subtitle, explanation and first entries for each background.
    """
    series = {s["id"]: s for s in data["series"]}
    how = {
        "rl": (
            "reinforcement-learning",
            "Value iteration, running live: orange spreads out from the green goal and the dot follows it. Click a cell to add or remove a wall.",
        ),
        "game": (
            "game-theory",
            "Replicator dynamics of rock-paper-scissors: populations circle the mixed equilibrium. Click inside the triangle to add one.",
        ),
        "ddia": (
            "ddia",
            "A sketch of replication: writes reach the leader, then the followers. Click the leader to take it down and watch another take over.",
        ),
    }
    out: dict[str, dict[str, Any]] = {}
    for key, (series_id, text) in how.items():
        titles = [p["title"] for p in data["posts"] if p["series"] == series_id]
        out[key] = {
            "title": series[series_id]["title"],
            "sub": series[series_id]["subtitle"],
            "how": text,
            "items": titles[:3],
        }
    out["reading"] = {
        "title": "Reading list",
        "sub": f"{len(data['papers'])} papers",
        "how": "One dot per paper, grouped by category. Hover a dot to see its title.",
        "items": [],
    }
    return out


SHORTLIST = [
    ("home", "Home. Particle head", "New: an original video of a particle head, with your topics flowing out of it."),
    ("3_map", "3. Work map", "Your current choice, with the photo removed."),
    ("3a_orbit", "3A. Constellation", "The map in 3-D, slowly turning, full width."),
    ("3b_assemble", "3B. Name to map", "Dots spell your name, then become the map."),
    ("4_race", "4. Optimizer race", "Your current choice."),
    ("4a_flow", "4A. Flow field", "Streams run downhill behind the race, full width."),
    ("4b_terrain", "4B. Terrain", "The loss as a 3-D surface you can turn."),
    ("pages", "Page backgrounds", "A different live background for each kind of page."),
]


def gallery() -> str:
    """Return the shortlist page."""
    cells = "".join(
        f'<figure><a href="{f}.html"><img src="../../screenshots/motion_{f}.png" alt="{t}"></a>'
        f"<figcaption><b><a href='{f}.html'>{t}</a></b><br>{d}</figcaption></figure>"
        for f, t, d in SHORTLIST
    )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Shortlist</title>'
        "<style>body{margin:24px;background:#111;color:#ddd;font:16px/1.5 system-ui}a{color:#9cc3ff}"
        "div{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:24px}"
        "figure{margin:0}img{width:100%;border:1px solid #333}</style></head><body><h1>Shortlist</h1>"
        '<p>Open each one; the pictures do not move. Earlier: <a href="1_attention.html">1 Attention</a>, '
        f'<a href="2_search.html">2 Ranked search</a>.</p><div>{cells}</div></body></html>\n'
    )


def main() -> None:
    """Rebuild round one, then write the new mock-ups and the shortlist."""
    base.main()
    data = base.load()
    body = base.sections(data)
    nodes, links = base.graph(data)
    src = base.HERE / "src"
    helpers = (src / "fx.js").read_text(encoding="utf-8")
    optim = helpers + (src / "optim.js").read_text(encoding="utf-8")
    graph_js = helpers + base.as_js("NODES", nodes) + base.as_js("LINKS", links)
    papers = [{"title": p["title"], "category": p.get("category") or "Other"} for p in data["papers"]]
    pages_js = helpers + base.as_js("PAPERS", papers) + base.as_js("SCENES", scenes(data))
    counts = Counter(p["category"] for p in papers)
    note = (
        '<div class="layout"><nav class="toc"></nav><main><section><h2>How this would work on the site</h2>'
        "<p>Each page names its background in its front matter, and only that script loads.</p></section></main></div>"
    )
    pages = {
        "home": base.page("Home", hero_head(), HEAD_CSS, "head.js", "", body),
        "3a_orbit": base.page("Constellation", hero_orbit(), CSS, "orbit.js", graph_js, body),
        "3b_assemble": base.page("Name to map", hero_assemble(), CSS + ASSEMBLE_CSS, "assemble.js", graph_js, body),
        "4a_flow": base.page("Flow field", hero_flow(), CSS, "flow.js", optim, body),
        "4b_terrain": base.page("Terrain", hero_terrain(), CSS, "terrain.js", optim, body),
        "pages": base.page("Page backgrounds", hero_pages(), CSS + PAGES_CSS, "pages.js", pages_js, note),
        "index": gallery(),
    }
    for name, html in pages.items():
        (base.HERE / f"{name}.html").write_text(html, encoding="utf-8")
        LOG.info("wrote %s.html", name)
    LOG.info("reading-list categories: %s", dict(counts))


if __name__ == "__main__":
    main()
