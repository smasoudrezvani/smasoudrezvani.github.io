"""Build four animated home-page mock-ups from the site's existing content.

Run with ``uv run --no-project --with pyyaml python build_motion.py``.
All four share the "B Family" look; each has one signature interaction.
"""

import json
import logging
import re
from collections import Counter
from html import escape
from pathlib import Path
from typing import Any

import yaml

LOG = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent
SITE = HERE.parents[2]
LIVE = "https://smasoudrezvani.github.io"
UP = "../../../"
PHOTO = UP + "assets/img/prof_pic.jpg"
LTR = "https://github.com/smasoudrezvani/mind-ltr"
TRIAGE = "https://github.com/smasoudrezvani/llm-ticket-triage"
DOI = "https://doi.org/10.1016/j.eswa.2025.130078"
STOP = set(
    "a an and are as at be by for from how in into is it its of on or that the this to was what when with".split()
)
MOON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">'
    '<path d="M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10z"/></svg>'
)


def front_matter(path: Path) -> tuple[dict[str, Any], str]:
    """Split a Jekyll file into its front matter and body.

    Args:
        path: Markdown file with a ``---`` header.

    Returns:
        The parsed header and the remaining text.
    """
    _, header, body = path.read_text(encoding="utf-8").split("---", 2)
    return yaml.safe_load(header), body


def load() -> dict[str, Any]:
    """Read posts, projects, papers, series and CV data from the site.

    Returns:
        A dictionary with one entry per content type.
    """
    posts = []
    for path in sorted((SITE / "_posts").glob("*.md")):
        meta, body = front_matter(path)
        posts.append({"title": meta["title"], "series": meta.get("series", ""), "tags": str(meta.get("tags", "")), "body": body})
    projects = []
    for path in sorted((SITE / "_projects").glob("*.md")):
        meta, body = front_matter(path)
        stem = Path(str(meta.get("img", "")).split()[0]).stem if meta.get("img") else ""
        image = SITE / "assets" / "img" / f"{stem}.png"
        projects.append(
            {
                "title": meta["title"],
                "description": meta["description"],
                "importance": meta["importance"],
                "url": f"{LIVE}/projects/{path.stem}/",
                "image": f"{UP}assets/img/{stem}.png" if stem and image.exists() else "",
                "body": body,
            }
        )
    return {
        "posts": posts,
        "projects": sorted(projects, key=lambda p: p["importance"]),
        "papers": yaml.safe_load((SITE / "_data" / "papers.yml").read_text(encoding="utf-8")),
        "series": yaml.safe_load((SITE / "_data" / "series.yml").read_text(encoding="utf-8")),
        "resume": json.loads((SITE / "assets" / "json" / "resume.json").read_text(encoding="utf-8")),
    }


def tokens(text: str) -> list[str]:
    """Tokenise text for search. Must match ``tokens`` in search.js.

    Args:
        text: Raw text.

    Returns:
        Lower-case terms without stop words, with a plural "s" removed.
    """
    words = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP]
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in words]


def search_docs(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Turn projects, posts and papers into a BM25 index.

    Args:
        data: Site content from :func:`load`.

    Returns:
        One record per item with its term counts and length.
    """
    series_url = {s["id"]: LIVE + s["url"] for s in data["series"]}
    raw = [("project", p["title"], p["url"], f"{p['description']} {p['body']}") for p in data["projects"]]
    raw += [
        ("post", p["title"], series_url.get(p["series"], f"{LIVE}/notes/"), f"{p['series']} {p['tags']} {p['body']}")
        for p in data["posts"]
    ]
    raw += [
        ("paper", p["title"], f"{LIVE}/reading-list/", f"{p.get('category', '')} {p.get('why', '')} {p.get('summary', '')}")
        for p in data["papers"]
    ]
    docs = []
    for kind, title, url, text in raw:
        terms = tokens(f"{title} {title} {title} {text}")
        docs.append({"k": kind, "t": title, "u": url, "n": len(terms), "tf": Counter(terms)})
    return docs


def graph(data: dict[str, Any]) -> tuple[list[dict[str, Any]], list[list[str]]]:
    """Build the node and link lists for the work map.

    Args:
        data: Site content from :func:`load`.

    Returns:
        Nodes and links, where each link is ``[parent_id, child_id]``.
    """
    nodes: list[dict[str, Any]] = [{"id": "me", "label": "Masoud Rezvani", "g": "me", "level": 0, "r": 14, "url": ""}]
    links: list[list[str]] = []

    def add(node_id: str, parent: str, label: str, group: str, level: int, radius: float, url: str) -> None:
        nodes.append({"id": node_id, "label": label, "g": group, "level": level, "r": radius, "url": url})
        links.append([parent, node_id])

    add("projects", "me", "Projects", "projects", 1, 12, f"{LIVE}/projects/")
    add("notes", "me", "Notes", "notes", 1, 12, f"{LIVE}/notes/")
    add("reading", "me", "Reading list", "reading", 1, 12, f"{LIVE}/reading-list/")
    add("research", "me", "Publications", "research", 1, 12, f"{LIVE}/publications/")
    for i, project in enumerate(data["projects"]):
        add(f"p{i}", "projects", project["title"], "projects", 2, 7, project["url"])
    add("eswa", "research", "WDAE-GAN, Expert Systems with Applications", "research", 2, 8, DOI)
    add("thesis", "research", "MSc thesis: the Muon optimizer", "research", 2, 8, f"{LIVE}/publications/")
    for series in data["series"]:
        add(series["id"], "notes", series["title"], "notes", 2, 8, LIVE + series["url"])
        for i, post in enumerate(p for p in data["posts"] if p["series"] == series["id"]):
            add(f"{series['id']}{i}", series["id"], post["title"], "notes", 3, 3.5, LIVE + series["url"])
    categories = sorted({p.get("category") or "Other" for p in data["papers"]})
    for category in categories:
        add(f"cat-{category}", "reading", f"Reading list: {category}", "reading", 2, 5, f"{LIVE}/reading-list/")
    for i, paper in enumerate(data["papers"]):
        add(f"r{i}", f"cat-{paper.get('category') or 'Other'}", paper["title"], "reading", 3, 2.8, f"{LIVE}/reading-list/")
    return nodes, links


def sections(data: dict[str, Any]) -> str:
    """Render the parts below the hero, shared by all four options.

    Args:
        data: Site content from :func:`load`.

    Returns:
        The contents sidebar and main column.
    """
    jobs = ""
    for job in data["resume"]["work"]:
        first, *rest = job["highlights"]
        more = "".join(f"<li>{escape(h)}</li>" for h in rest)
        end = "now" if job["endDate"] == "Present" else job["endDate"][:4]
        jobs += (
            f'<li><p class="when">{job["startDate"][:4]} to {end}</p><b>{escape(job["position"])}, {escape(job["name"])}</b>'
            f"<div>{escape(first)}</div><details><summary>More</summary><ul>{more}</ul></details></li>"
        )
    rows = ""
    for p in data["projects"]:
        peek = f' data-img="{p["image"]}"' if p["image"] else ""
        rows += (
            f'<a href="{p["url"]}"{peek}><span><b>{escape(p["title"])}</b><small>{escape(p["description"])}</small></span>'
            '<span class="arrow">&rarr;</span></a>'
        )
    counts = Counter(p["series"] for p in data["posts"])
    notes = "".join(
        f'<a href="{LIVE}{s["url"]}"><span><b>{escape(s["title"])}</b><small>{escape(s["subtitle"])}</small></span>'
        f'<span class="arrow">{counts[s["id"]]} parts &rarr;</span></a>'
        for s in data["series"]
    )
    return f"""<div class="layout">
<nav class="toc"><a href="#building">What I'm building</a><a href="#publications">Publications</a><a href="#experience">Experience</a><a href="#projects">Projects</a><a href="#notes">Notes</a></nav>
<main>
<section id="building"><h2>What I'm building</h2>
<p><b><a href="{LTR}">Learning-to-Rank News Recommender</a></b>: hybrid BM25 + FAISS candidate generation into a LambdaMART ranker with MMR diversity; position-bias correction via IPW (+6% NDCG@10 in a synthetic simulator).</p>
<p><b><a href="{TRIAGE}">LLM Support-Ticket Triage</a></b>: Llama-3.2-3B fine-tuned with 4-bit QLoRA for structured-JSON classification (99% eval token accuracy, 0.75% of params trained).</p>
<p><b>Production RAG at Talk360</b>: hybrid retrieval + cross-encoder reranking, 98% faithfulness, prompt-injection defenses.</p></section>
<section id="publications"><h2>Publications</h2>
<p><a href="{DOI}">WDAE-GAN: a hybrid dual autoencoder and generative adversarial framework with wavelet denoising for credit card fraud detection</a>. Expert Systems with Applications.</p>
<p class="note">MSc thesis: Evaluating the Muon Optimizer, from symbolic recovery in signomial models to high-dimensional LLM adaptation.</p></section>
<section id="experience"><h2>Experience</h2><ol class="time">{jobs}</ol></section>
<section id="projects"><h2>Projects</h2><div class="rows">{rows}</div></section>
<section id="notes"><h2>Notes</h2><div class="rows">{notes}</div></section>
</main>
</div>"""


IDENTITY = (
    f'<div class="id"><img src="{PHOTO}" alt="Masoud Rezvani"><div><h1>Masoud Rezvani</h1>'
    "<p>ML Engineer | Data Scientist. Amsterdam, University of Amsterdam.</p></div></div>"
)


def hero_attention() -> str:
    """Return the hero where words in the introduction point to related work."""

    def tok(text: str, weights: str) -> str:
        return f'<button type="button" class="tok" data-w="{weights}">{text}</button>'

    cards = [
        ("ltr", "News recommender", "BM25 + FAISS, LambdaMART", LTR),
        ("triage", "Ticket triage", "QLoRA on Llama-3.2-3B", TRIAGE),
        ("rag", "Production RAG", "Talk360", "#building"),
        ("fraud", "Fraud and pricing", "Baly.iq, Snapp!", "#experience"),
        ("eswa", "WDAE-GAN", "Journal paper", DOI),
        ("thesis", "Muon optimizer", "MSc thesis", "#publications"),
    ]
    row = "".join(
        f'<a class="card" data-id="{i}" href="{u}"><code class="w"></code><b>{t}</b><span>{s}</span></a>'
        for i, t, s, u in cards
    )
    return f"""<div class="stage" id="attn">{IDENTITY}
<p class="bio">I am Masoud Rezvani (Masoud Rezvaninejad), an {tok("ML Engineer", "ltr:3,triage:3,rag:3,fraud:2")}
with 5+ years in data, ~3 of them deploying and operating {tok("production ML", "rag:4,fraud:5,ltr:1")} systems.
{tok("MSc in Data Science", "thesis:6,eswa:1")} from the University of Amsterdam. Currently an AI Engineer Intern at
{tok("Talk360", "rag:9,triage:1")}; previously {tok("fraud-detection", "fraud:6,eswa:4")} and
{tok("pricing", "fraud:1")} models at Baly.iq and Snapp! scoring ~200K trips/day (~$500K/year prevented losses).</p>
<div class="cards">{row}</div>
<p class="cap">Hover or tap an underlined phrase. It attends to my related work, like attention in a transformer. The weights are set by hand.</p>
<svg aria-hidden="true"></svg></div>"""


ATTENTION_CSS = """
.bio { font-size: clamp(19px, 2.2vw, 25px); line-height: 1.75; max-width: 40em; margin: 26px 0 90px; }
.tok { border: 0; border-bottom: 2px dotted var(--acc); background: none; padding: 0 1px; line-height: inherit;
  transition: background 0.2s; }
.tok.on { background: color-mix(in srgb, var(--acc) 24%, transparent); border-bottom-style: solid; }
.cards { display: grid; grid-template-columns: repeat(6, minmax(0, 1fr)); gap: 12px; }
.card { position: relative; border: 1px solid var(--line); border-radius: 8px; padding: 10px 12px; color: var(--ink);
  text-decoration: none; background: var(--bg); line-height: 1.35; transition: opacity 0.3s, transform 0.3s, border-color 0.3s; }
.card span { display: block; font-size: 13px; color: var(--soft); margin-top: 3px; }
.card code { display: block; height: 20px; font-size: 13px; color: var(--acc); }
.card.off { opacity: 0.35; }
.card:not(.off) { border-color: var(--acc); transform: translateY(calc(var(--w, 0) * -10px)); }
#attn svg { position: absolute; inset: 0; width: 100%; height: 100%; pointer-events: none; overflow: visible; }
#attn svg path { fill: none; stroke: var(--acc); stroke-linecap: round; }
@media (max-width: 880px) { .bio { margin-bottom: 20px; } .cards { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
"""


def hero_search() -> str:
    """Return the hero that ranks the site's content with BM25 as you type."""
    chips = "".join(
        f'<button type="button">{c}</button>'
        for c in ["fraud detection", "reinforcement learning", "ranking", "replication", "optimizer", "retrieval"]
    )
    return f"""<div class="stage" id="search">{IDENTITY}
<label for="q">Search my work and watch it get ranked</label>
<input id="q" type="search" autocomplete="off" placeholder="Try: fraud, ranking, transformers">
<div class="chips">{chips}</div>
<div class="board"><div><div class="field"></div>
<div class="key"><i class="project"></i> projects <i class="post"></i> posts <i class="paper"></i> papers I read</div></div>
<ol></ol></div>
<p class="cap status" aria-live="polite"></p></div>"""


SEARCH_CSS = """
#search label { display: block; margin: 24px 0 6px; font-weight: 600; font-size: 20px; }
#search input { width: 100%; font: 20px "Source Sans 3", sans-serif; color: var(--ink); background: var(--bg);
  border: 1px solid var(--line); border-radius: 8px; padding: 12px 16px; }
.chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0 18px; }
.chips button { font-size: 14px; background: none; border: 1px solid var(--line); border-radius: 20px; padding: 2px 12px; }
.chips button:hover { border-color: var(--acc); }
.board { display: grid; grid-template-columns: 290px minmax(0, 1fr); gap: 32px; min-height: 250px; }
.field { display: grid; grid-template-columns: repeat(13, 14px); gap: 8px; }
i.project, i.post, i.paper { display: block; width: 14px; height: 14px; border-radius: 3px; transition: opacity 0.35s; }
i.project { background: var(--acc); } i.post { background: var(--link); } i.paper { background: var(--violet); }
.field i.miss { opacity: 0.14; } .field i.pick { outline: 2px solid var(--ink); outline-offset: 1px; }
.key { display: flex; align-items: center; gap: 6px; font-size: 13px; color: var(--soft); margin-top: 12px; }
.key i { width: 10px; height: 10px; margin-left: 8px; }
.ghost { position: fixed; z-index: 9; pointer-events: none; }
.board ol { list-style: none; margin: 0; padding: 0; }
.board li { display: grid; grid-template-columns: 14px minmax(0, 1fr) 90px 48px; gap: 12px; align-items: center;
  border-bottom: 1px solid var(--line); padding: 6px 0; }
.board li > i { opacity: 0; }
.board li a, .board li .bar, .board li code { opacity: 0; transform: translateX(10px); transition: 0.3s; }
.board li.in > i, .board li.in a, .board li.in .bar, .board li.in code { opacity: 1; transform: none; }
.board li a { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; color: var(--ink); }
.bar { height: 6px; background: var(--line); border-radius: 3px; overflow: hidden; }
.bar span { display: block; height: 100%; background: var(--acc); }
.board code { font-size: 13px; color: var(--soft); text-align: right; }
@media (max-width: 760px) { .board { grid-template-columns: minmax(0, 1fr); } .field { grid-template-columns: repeat(auto-fill, 14px); }
  .board li { grid-template-columns: 14px minmax(0, 1fr) 44px; } .board .bar { display: none; } }
"""


def hero_map() -> str:
    """Return the hero with a draggable map of everything on the site."""
    legend = "".join(
        f'<button type="button" data-g="{g}"><i style="background:var({c})"></i>{t}</button>'
        for g, c, t in [
            ("projects", "--acc", "Projects"),
            ("notes", "--link", "Notes"),
            ("reading", "--violet", "Reading list"),
            ("research", "--ok", "Publications"),
        ]
    )
    return f"""<div class="stage" id="map">
<div class="id"><div><h1>Masoud Rezvani</h1><p>ML Engineer | Data Scientist. Everything on this site, connected.</p></div></div>
<canvas aria-label="Map of projects, notes, reading list and publications"></canvas><div class="tip" hidden></div>
<div class="legend">{legend}</div>
<p class="cap">Drag any dot. Hover to see what it is, click to open it.</p></div>"""


MAP_CSS = """
#map canvas { display: block; width: 100%; height: min(62vh, 560px); touch-action: pan-y; }
.tip { position: absolute; transform: translateX(-50%); max-width: 260px; padding: 4px 10px; border-radius: 6px;
  background: var(--bg); border: 1px solid var(--line); font-size: 14px; line-height: 1.4; pointer-events: none;
  margin-top: 70px; }
.legend { display: flex; flex-wrap: wrap; gap: 8px; }
.legend button { display: flex; align-items: center; gap: 7px; font-size: 14px; background: none;
  border: 1px solid var(--line); border-radius: 20px; padding: 3px 14px; }
.legend i { width: 10px; height: 10px; border-radius: 50%; }
@media (max-width: 880px) { #map canvas { height: 620px; } }
"""


def hero_race() -> str:
    """Return the hero where AdamW and Muon descend a loss surface."""
    return f"""<div class="stage" id="race"><div class="intro">{IDENTITY}
<p class="bio">An ML Engineer with 5+ years in data. My MSc thesis studied the Muon optimizer. Here it is against AdamW.</p>
<div class="score"><span><i style="background:var(--acc)"></i>Muon <code class="muon">0</code></span>
<span><i style="background:var(--link)"></i>AdamW <code class="adam">0</code></span><span>step <code class="step">0</code></span></div>
<button type="button" class="replay">Replay</button></div>
<div><canvas aria-label="Paths of AdamW and Muon across a loss surface"></canvas>
<p class="cap">Click anywhere to drop both optimizers there. The circle is the minimum; numbers are the current loss.
A two-weight toy, not a benchmark: the weights form a 1&times;2 matrix, where Muon's step is the normalised momentum.</p></div></div>"""


RACE_CSS = """
#race { display: grid; grid-template-columns: minmax(0, 4fr) minmax(0, 6fr); gap: 32px; align-items: center; }
.intro .bio { font-size: 20px; }
#race .id h1 { font-size: 34px; }
#race .id img { width: 76px; height: 76px; }
.score { display: flex; flex-wrap: wrap; gap: 8px 22px; margin-bottom: 14px; }
.score i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; }
.replay { background: none; border: 1px solid var(--line); border-radius: 6px; padding: 4px 16px; }
.replay:hover { border-color: var(--acc); }
#race canvas { display: block; width: 100%; aspect-ratio: 11 / 8; background: var(--bg); border: 1px solid var(--line);
  border-radius: 8px; cursor: crosshair; }
@media (max-width: 880px) { #race { grid-template-columns: minmax(0, 1fr); } }
"""


def page(name: str, hero: str, css: str, js: str, data_js: str, body: str) -> str:
    """Assemble one self-contained mock-up.

    Args:
        name: Option name for the browser tab.
        hero: HTML of the signature section.
        css: CSS for the signature section.
        js: Script file for the signature section.
        data_js: Constants that script needs.
        body: Shared sections from :func:`sections`.

    Returns:
        The complete HTML document.
    """
    src = HERE / "src"
    base_css = (src / "base.css").read_text(encoding="utf-8")
    scripts = (src / "base.js").read_text(encoding="utf-8")
    nav = "".join(
        f'<a href="{LIVE}{u}">{t}</a>'
        for t, u in [
            ("Notes", "/notes/"),
            ("Reading list", "/reading-list/"),
            ("Publications", "/publications/"),
            ("Projects", "/projects/"),
            ("CV", "/cv/"),
        ]
    )
    return (
        '<!doctype html>\n<html lang="en" data-theme="dark">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{name}: Masoud Rezvani</title>\n"
        '<link href="https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">\n'
        f"<style>{base_css}{css}</style>\n"
        '<script>try{document.documentElement.dataset.theme=localStorage.getItem("lab-theme")||"dark"}catch(e){}</script>\n'
        f'</head>\n<body>\n<div class="top"><b>Masoud Rezvani</b><a href="index.html">All options</a>{nav}'
        f'<button type="button" class="theme" aria-label="Light or dark">{MOON}</button></div>\n'
        f'<header class="hero">{hero}</header>\n{body}\n'
        f"<script>{scripts}</script>\n<script>{data_js}</script>\n"
        f"<script>{(src / js).read_text(encoding='utf-8')}</script>\n</body>\n</html>\n"
    )


def as_js(name: str, value: object) -> str:
    """Serialise a value as a JavaScript constant safe inside a script tag."""
    text = json.dumps(value, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"const {name}={text};"


OPTIONS = [
    ("1_attention", "1. Attention", "Words in your introduction point to the related work."),
    ("2_search", "2. Ranked search", "Visitors search your work and see it get ranked."),
    ("3_map", "3. Work map", "Everything on your site as a draggable map."),
    ("4_race", "4. Optimizer race", "Muon against AdamW on a surface you can click."),
]


def gallery() -> str:
    """Return the index page listing the four options."""
    cells = "".join(
        f'<figure><a href="{f}.html"><img src="../../screenshots/motion_{f}.png" alt="{t}"></a>'
        f"<figcaption><b><a href='{f}.html'>{t}</a></b><br>{d}</figcaption></figure>"
        for f, t, d in OPTIONS
    )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Animated options</title>'
        "<style>body{margin:24px;background:#111;color:#ddd;font:16px/1.5 system-ui}a{color:#9cc3ff}"
        "div{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:24px}"
        "figure{margin:0}img{width:100%;border:1px solid #333}</style></head><body>"
        f"<h1>Animated options</h1><p>Open each one; the pictures do not move.</p><div>{cells}</div></body></html>\n"
    )


def main() -> None:
    """Write the four mock-ups and the gallery next to this script."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    data = load()
    body = sections(data)
    nodes, links = graph(data)
    pages = {
        "1_attention": page("Attention", hero_attention(), ATTENTION_CSS, "attention.js", "", body),
        "2_search": page("Ranked search", hero_search(), SEARCH_CSS, "search.js", as_js("DOCS", search_docs(data)), body),
        "3_map": page("Work map", hero_map(), MAP_CSS, "map.js", as_js("NODES", nodes) + as_js("LINKS", links), body),
        "4_race": page("Optimizer race", hero_race(), RACE_CSS, "race.js", (HERE / "src" / "optim.js").read_text(encoding="utf-8"), body),
        "index": gallery(),
    }
    for name, html in pages.items():
        (HERE / f"{name}.html").write_text(html, encoding="utf-8")
        LOG.info("wrote %s.html (%d KB)", name, len(html.encode()) // 1024)
    LOG.info("%d posts, %d projects, %d papers, %d map nodes", len(data["posts"]), len(data["projects"]), len(data["papers"]), len(nodes))


if __name__ == "__main__":
    main()
