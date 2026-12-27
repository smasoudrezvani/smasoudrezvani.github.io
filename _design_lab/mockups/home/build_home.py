"""Build four home-page mock-ups that share the same content.

Run from anywhere: ``python build_home.py``. Output goes next to this file.
The results chart is read from the trl-text2sql-grpo project page, so its
numbers are never retyped here.
"""

import logging
import re
from pathlib import Path

LOG = logging.getLogger(__name__)
HERE = Path(__file__).resolve().parent
CHART_SOURCE = Path("C:/Codes/trl-text2sql-grpo/site/index.html")
PHOTO = "../../../assets/img/prof_pic.jpg"

PAGE_URL = "https://trl-text2sql-grpo-site.vercel.app/"
REPO = "https://github.com/smasoudrezvani/trl-text2sql-grpo"
DATA = "https://huggingface.co/datasets/smasoudrezvani/trl-text2sql-grpo-bird-dev-results"
DOI = "https://doi.org/10.1016/j.eswa.2025.130078"
LTR = "https://github.com/smasoudrezvani/mind-ltr"
TRIAGE = "https://github.com/smasoudrezvani/llm-ticket-triage"
LINKS = [
    ("GitHub", "https://github.com/smasoudrezvani"),
    ("Google Scholar", "https://scholar.google.com/citations?user=V1flNroAAAAJ"),
    ("LinkedIn", "https://www.linkedin.com/in/smasoudrezvani"),
    ("CV", "../../../assets/pdf/Masoud_Rezvaninejad_CV.pdf"),
]
TITLE = "Teaching a small model to write SQL with reinforcement learning"
TEASER = (
    "Fine-tuning, then GRPO with a reward that runs the query. Fine-tuning does most "
    "of the work. GRPO adds 1.8 points on top, in a single training run."
)
INTRO = (
    "I work on post-training and evaluation. Before that I spent about three years "
    "building and running fraud and pricing models on live ride-hailing traffic. "
    "MSc in Data Science, University of Amsterdam."
)
OPEN_SOURCE = [
    ("vLLM", "77599", "vllm-project/vllm", "Apply LoRA adapters on the packed qkv projection of Phi-3, Phi-4 and StarCoder"),
    ("vLLM", "75850", "vllm-project/vllm", "Fix unreachable structured-output choices that share a prefix"),
    ("Mistral cookbook", "454", "mistralai/cookbook", "Text-to-SQL evaluation notebook on BIRD"),
]
SERIES = [
    ("Jun 2026", "Designing Data-Intensive Applications", "14 parts"),
    ("Apr 2026", "Game theory", "6 parts"),
    ("Apr 2026", "Reinforcement learning", "8 parts"),
    ("Mar 2026", "Paper deep-dives", "2 posts"),
]
JOBS = [
    ("2026 to now", "AI Engineer Intern", "Talk360", "Retrieval system, agents for abuse alerts, LLM-as-judge regression checks."),
    ("2023 to 2025", "Data Scientist", "Baly.iq", "Fraud detection and surge pricing in production; switchback A/B tests."),
    ("2020 to 2023", "Data Analyst", "Snapp!", "Trip, cancellation and fraud dashboards; SQL on large event data."),
]

FONTS = (
    '<link href="https://fonts.googleapis.com/css2?'
    "family=Newsreader:opsz,wght@6..72,400;6..72,600&family=IBM+Plex+Mono:wght@400;500"
    "&family=IBM+Plex+Sans:wght@400;500;600&family=Source+Sans+3:wght@400;600;700"
    '&display=swap" rel="stylesheet">'
)

BASE_CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--ink); }
a { color: var(--link); text-underline-offset: 3px; }
a:focus-visible, button:focus-visible { outline: 2px solid var(--acc); outline-offset: 2px; }
.top { display: flex; flex-wrap: wrap; gap: 8px 22px; align-items: center; padding: 14px 24px;
  border-bottom: 1px solid var(--line); font-size: 15px; }
.top a { color: var(--soft); text-decoration: none; }
.top a:hover { color: var(--ink); }
.top button { margin-left: auto; font: inherit; color: var(--ink); background: none;
  border: 1px solid var(--line); border-radius: 4px; padding: 5px 12px; cursor: pointer; }
.links { display: flex; flex-wrap: wrap; gap: 6px 20px; }
.chart { display: block; width: 100%; height: auto; }
.chart text { font: 13px var(--chart-font, system-ui), sans-serif; fill: var(--ink); }
.chart .axis { fill: var(--soft); font-size: 12px; }
.chart .grid { stroke: var(--line); }
.chart .bar { fill: var(--bar); }
.chart .bar.hi { fill: var(--acc); }
.chart .ci { stroke: var(--ink); stroke-width: 1.2; }
.cap { font-size: 14px; color: var(--soft); margin: 6px 0 0; }
.open { font-size: 0.85em; color: var(--soft); border: 1px solid var(--line);
  border-radius: 3px; padding: 0 5px; white-space: nowrap; }
"""

SCRIPT = """
<script>
const root = document.documentElement;
function flip() {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
  try { localStorage.setItem("lab-theme", root.dataset.theme); } catch (e) {}
}
try { root.dataset.theme = localStorage.getItem("lab-theme") || "dark"; } catch (e) {}
</script>
"""


def load_chart() -> str:
    """Return the results chart SVG from the published project page.

    Returns:
        The ``<svg class="chart">`` element as text.

    Raises:
        ValueError: If the page no longer contains the chart.
    """
    html = CHART_SOURCE.read_text(encoding="utf-8")
    found = re.search(r'<svg[^>]*class="chart".*?</svg>', html, re.DOTALL)
    if found is None:
        raise ValueError(f"No chart found in {CHART_SOURCE}")
    return found.group(0)


CAPTION = (
    '<p class="cap">Execution accuracy on BIRD dev, 1,534 questions on databases not seen '
    "in training. 95% bootstrap intervals, one training run per model.</p>"
)


def page(name: str, palette: str, css: str, body: str, fonts: str = FONTS) -> str:
    """Wrap a body in a full HTML document with a dark-default theme switch.

    Args:
        name: Short design name, used in the browser tab.
        palette: CSS custom properties for both themes.
        css: Design-specific CSS.
        body: Page body without the top bar.
        fonts: Web-font tag, or an empty string for system fonts only.

    Returns:
        The complete HTML document.
    """
    top = (
        '<div class="top"><a href="index.html">All options</a><a href="#research">Research</a>'
        '<a href="#writing">Writing</a><a href="#experience">Experience</a>'
        '<button type="button" onclick="flip()">Light / dark</button></div>'
    )
    return (
        '<!doctype html>\n<html lang="en" data-theme="dark">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{name}: Masoud Rezvani</title>\n{fonts}\n"
        f"<style>{palette}{BASE_CSS}{css}</style>\n{SCRIPT}</head>\n"
        f"<body>\n{top}\n{body}\n</body>\n</html>\n"
    )


def link_row() -> str:
    """Return the profile links as one row."""
    return '<div class="links">' + "".join(f'<a href="{u}">{t}</a>' for t, u in LINKS) + "</div>"


def pr_link(repo: str, number: str, text: str) -> str:
    """Return a linked pull-request title marked as still open."""
    return f'<a href="https://github.com/{repo}/pull/{number}">{text}</a> <span class="open">open PR</span>'


def journal(chart: str) -> str:
    """Writing-first layout: serif headlines, numbered sections, dated archive."""
    palette = """
:root { --bg:#0e1014; --ink:#ecebe6; --soft:#9a9da6; --line:#262a33; --link:#a9bcff;
  --acc:#8fa8ff; --bar:#3a4050; --panel:#14171d; }
[data-theme="light"] { --bg:#f7f6f2; --ink:#1b1c20; --soft:#5d606a; --line:#dcdad2;
  --link:#2f47b8; --acc:#4159c9; --bar:#c9c8c0; --panel:#fffefa; }
"""
    css = """
body { font: 17px/1.65 "IBM Plex Sans", sans-serif; --chart-font: "IBM Plex Mono"; }
.wrap { max-width: 1140px; margin: 0 auto; padding: 0 28px 90px; }
h1 { font: 400 clamp(48px, 7vw, 82px)/1 Newsreader, serif; margin: 70px 0 14px; letter-spacing: -0.02em; }
.kick, .num, .meta { font: 500 12px/1.6 "IBM Plex Mono", monospace; letter-spacing: 0.1em; text-transform: uppercase; }
.kick { color: var(--acc); }
.intro { max-width: 34em; }
.num { color: var(--soft); border-top: 1px solid var(--line); padding-top: 10px; margin: 62px 0 26px; }
.meta { color: var(--soft); margin: 0 0 6px; }
h2 { font: 600 clamp(30px, 3.6vw, 44px)/1.1 Newsreader, serif; margin: 0 0 12px; }
h3 { font: 600 21px/1.25 Newsreader, serif; margin: 0 0 6px; }
.split { display: grid; grid-template-columns: minmax(0, 1.7fr) minmax(0, 1fr); gap: 40px; }
.fig { background: var(--panel); border: 1px solid var(--line); padding: 20px; margin: 22px 0 14px; }
.side article { border-bottom: 1px solid var(--line); padding: 0 0 20px; margin: 0 0 20px; font-size: 15px; }
.side p { margin: 0; color: var(--soft); }
.row { display: grid; grid-template-columns: 120px minmax(0, 1fr) 90px; gap: 18px; padding: 16px 0;
  border-bottom: 1px solid var(--line); }
.row .t { font: 600 20px/1.35 Newsreader, serif; }
@media (max-width: 820px) { .split { grid-template-columns: minmax(0, 1fr); }
  .row { grid-template-columns: minmax(0, 1fr); gap: 2px; } }
"""
    writing = "".join(
        f'<div class="row"><span class="meta">{d}</span><span class="t">{t}</span><span class="meta">{n}</span></div>'
        for d, t, n in SERIES
    )
    jobs = "".join(
        f'<div class="row"><span class="meta">{w}</span><span><span class="t">{r}, {c}</span><br>{s}</span><span></span></div>'
        for w, r, c, s in JOBS
    )
    prs = "<br>".join(pr_link(repo, n, t) for _, n, repo, t in OPEN_SOURCE[:2])
    body = f"""<div class="wrap">
<h1>Masoud Rezvani</h1>
<p class="kick">ML engineer &middot; Amsterdam</p>
<p class="intro">{INTRO}</p>
{link_row()}
<p class="num" id="research">01 &middot; Featured</p>
<div class="split">
<article>
<p class="meta">Experiment &middot; Dec 2026</p>
<h2><a href="{PAGE_URL}">{TITLE}</a></h2>
<p>{TEASER}</p>
<div class="fig">{chart}{CAPTION}</div>
<div class="links"><a href="{PAGE_URL}">Read the write-up</a><a href="{REPO}">Code</a><a href="{DATA}">Per-question results</a></div>
</article>
<div class="side">
<article><p class="meta">Paper &middot; Expert Systems with Applications</p>
<h3><a href="{DOI}">WDAE-GAN for credit-card fraud detection</a></h3>
<p>Dual autoencoder and GAN framework with wavelet denoising.</p></article>
<article><p class="meta">Open source &middot; Dec 2026</p><h3>Bug fixes for vLLM</h3><p>{prs}</p></article>
<article><p class="meta">Project</p><h3><a href="{LTR}">Learning-to-rank news recommender</a></h3>
<p>BM25 and FAISS retrieval, LambdaMART ranking, position-bias correction.</p></article>
<article><p class="meta">MSc thesis</p><h3>Muon against AdamW</h3><p>Preprint in preparation.</p></article>
</div>
</div>
<p class="num" id="writing">02 &middot; Notes</p>
{writing}
<p class="num" id="experience">03 &middot; Experience</p>
{jobs}
</div>"""
    return page("A Journal", palette, css, body)


def family(chart: str) -> str:
    """Same look as the chosen project page: banner, contents sidebar, note boxes."""
    palette = """
:root { --bg:#12151a; --banner:#171b21; --ink:#e6e8eb; --soft:#a3abb6; --line:#2c323b;
  --acc:#ffae33; --link:#8ab4ff; --bar:#4a5260; --note:#1a1e24; }
[data-theme="light"] { --bg:#ffffff; --banner:#fffaf0; --ink:#1f2328; --soft:#59636e;
  --line:#e5e7eb; --acc:#ff9d00; --link:#2563eb; --bar:#cbd5e1; --note:#fffdf7; }
"""
    css = """
body { font: 17px/1.7 "Source Sans 3", sans-serif; --chart-font: "Source Sans 3"; }
.top { background: var(--banner); }
.banner { text-align: center; background: var(--banner); border-bottom: 1px solid var(--line); padding: 52px 20px 34px; }
.banner img { width: 112px; height: 112px; border-radius: 50%; object-fit: cover; }
.banner h1 { font-size: clamp(32px, 4vw, 46px); line-height: 1.15; margin: 12px 0 4px; }
.banner p { color: var(--soft); max-width: 40em; margin: 0 auto 16px; }
.banner .links { justify-content: center; }
.layout { display: grid; grid-template-columns: 200px minmax(0, 720px); gap: 48px; justify-content: center; padding: 44px 24px 90px; }
.toc { position: sticky; top: 24px; align-self: start; border-left: 2px solid var(--line); padding-left: 14px; font-size: 14px; }
.toc a { display: block; color: var(--soft); text-decoration: none; }
h2 { font-size: 27px; margin: 1.8em 0 0.5em; } h2:first-child { margin-top: 0; }
h3 { font-size: 20px; margin: 1.4em 0 0.2em; }
.note { border: 1px solid var(--line); border-left: 4px solid var(--acc); background: var(--note); padding: 12px 16px; }
.job { display: grid; grid-template-columns: 110px minmax(0, 1fr); gap: 16px; margin-bottom: 14px; }
.job span:first-child { color: var(--soft); font-size: 15px; }
@media (max-width: 860px) { .layout { grid-template-columns: minmax(0, 1fr); } .toc { display: none; }
  .job { grid-template-columns: minmax(0, 1fr); gap: 0; } }
"""
    jobs = "".join(
        f'<div class="job"><span>{w}</span><span><b>{r}, {c}</b><br>{s}</span></div>' for w, r, c, s in JOBS
    )
    prs = "".join(f"<li>{name}: {pr_link(repo, n, t)}</li>" for name, n, repo, t in OPEN_SOURCE)
    writing = "".join(f"<li>{t}, {n} ({d})</li>" for d, t, n in SERIES)
    body = f"""<header class="banner">
<img src="{PHOTO}" alt="Masoud Rezvani">
<h1>Masoud Rezvani</h1>
<p>ML engineer in Amsterdam. {INTRO}</p>
{link_row()}
</header>
<div class="layout">
<nav class="toc"><a href="#research">Research</a><a href="#projects">Projects</a><a href="#oss">Open source</a><a href="#experience">Experience</a><a href="#writing">Notes</a></nav>
<main>
<h2 id="research">Research</h2>
<h3><a href="{PAGE_URL}">{TITLE}</a></h3>
<p>{TEASER}</p>
{chart}{CAPTION}
<p><a href="{PAGE_URL}">Write-up</a> / <a href="{REPO}">code</a> / <a href="{DATA}">per-question results</a></p>
<h3><a href="{DOI}">WDAE-GAN for credit-card fraud detection</a></h3>
<p>Peer-reviewed, Expert Systems with Applications.</p>
<h3>Muon against AdamW</h3>
<p class="note">MSc thesis, University of Amsterdam. Preprint in preparation.</p>
<h2 id="projects">Projects</h2>
<h3><a href="{LTR}">Learning-to-rank news recommender</a></h3>
<p>BM25 and FAISS retrieval into a LambdaMART ranker with MMR diversity and position-bias correction.</p>
<h3><a href="{TRIAGE}">Support-ticket triage with a small LLM</a></h3>
<p>Llama-3.2-3B fine-tuned with 4-bit QLoRA to return structured JSON.</p>
<h2 id="oss">Open source</h2><ul>{prs}</ul>
<h2 id="experience">Experience</h2>{jobs}
<h2 id="writing">Notes</h2><ul>{writing}</ul>
</main>
</div>"""
    return page("B Family", palette, css, body)


def plain() -> str:
    """One narrow column, system serif, no web fonts and no figures."""
    palette = """
:root { --bg:#151515; --ink:#dedbd4; --soft:#96928a; --line:#32302c; --link:#9cc3ff; --acc:#9cc3ff; }
[data-theme="light"] { --bg:#fffffc; --ink:#222; --soft:#6a6a66; --line:#e3e1da; --link:#0645ad; --acc:#0645ad; }
"""
    css = """
body { font: 18px/1.65 Charter, "Iowan Old Style", Georgia, serif; }
.wrap { max-width: 660px; margin: 0 auto; padding: 44px 22px 90px; }
.me { display: flex; gap: 20px; align-items: center; }
.me img { width: 96px; height: 96px; border-radius: 6px; object-fit: cover; }
h1 { font-size: 30px; margin: 0; }
h2 { font-size: 20px; margin: 2.2em 0 0.4em; border-bottom: 1px solid var(--line); padding-bottom: 4px; }
ul { padding-left: 20px; } li { margin-bottom: 8px; }
.d { color: var(--soft); display: inline-block; min-width: 6.4em; }
"""
    prs = "".join(f"<li>{name}: {pr_link(repo, n, t)}</li>" for name, n, repo, t in OPEN_SOURCE)
    jobs = "".join(f"<li><span class='d'>{w}</span> {r}, {c}. {s}</li>" for w, r, c, s in JOBS)
    writing = "".join(f"<li><span class='d'>{d}</span> {t}, {n}</li>" for d, t, n in SERIES)
    body = f"""<div class="wrap">
<div class="me"><img src="{PHOTO}" alt="Masoud Rezvani"><div><h1>Masoud Rezvani</h1>ML engineer, Amsterdam</div></div>
<p>{INTRO}</p>
{link_row()}
<h2 id="research">Research and projects</h2>
<ul>
<li><a href="{PAGE_URL}">{TITLE}</a>. SFT then GRPO reaches 54.6% execution accuracy on BIRD dev, against 52.8% for SFT alone (one run each). <a href="{REPO}">code</a></li>
<li><a href="{DOI}">WDAE-GAN for credit-card fraud detection</a>, Expert Systems with Applications.</li>
<li>Muon against AdamW, MSc thesis. Preprint in preparation.</li>
<li><a href="{LTR}">Learning-to-rank news recommender</a> and <a href="{TRIAGE}">support-ticket triage</a>.</li>
</ul>
<h2>Open source</h2><ul>{prs}</ul>
<h2 id="experience">Experience</h2><ul>{jobs}</ul>
<h2 id="writing">Notes</h2><ul>{writing}</ul>
</div>"""
    return page("C Plain", palette, css, body, fonts="")


def ledger() -> str:
    """Evidence-first layout: every result with how it was measured and its proof."""
    palette = """
:root { --bg:#101312; --ink:#e4e8e4; --soft:#96a099; --line:#29302c; --link:#8fd0b0; --acc:#8fd0b0; }
[data-theme="light"] { --bg:#fbfcfa; --ink:#18201c; --soft:#57635c; --line:#dbe1dc; --link:#14684a; --acc:#14684a; }
"""
    css = """
body { font: 16px/1.6 "IBM Plex Sans", sans-serif; }
.wrap { max-width: 1080px; margin: 0 auto; padding: 0 28px 90px; }
.who { margin: 52px 0 0; font: 500 13px "IBM Plex Mono", monospace; color: var(--acc); }
h1 { font: 600 clamp(32px, 4.6vw, 54px)/1.1 "IBM Plex Sans", sans-serif; letter-spacing: -0.02em; margin: 12px 0 14px; max-width: 16em; }
.intro { max-width: 38em; color: var(--soft); }
h2 { font-size: 20px; margin: 52px 0 4px; }
.why { color: var(--soft); margin: 0 0 8px; font-size: 14px; }
table { width: 100%; border-collapse: collapse; table-layout: fixed; }
th { text-align: left; font: 500 12px "IBM Plex Mono", monospace; color: var(--soft); text-transform: uppercase; }
th, td { border-bottom: 1px solid var(--line); padding: 14px 16px 14px 0; vertical-align: top; }
th:nth-child(1) { width: 24%; } th:nth-child(2) { width: 30%; } th:nth-child(4) { width: 14%; }
td.big { font: 500 19px/1.4 "IBM Plex Mono", monospace; }
td.big small { display: block; font: 400 14px/1.5 "IBM Plex Sans", sans-serif; color: var(--soft); }
ul { padding-left: 18px; }
@media (max-width: 760px) { thead { display: none; } table, tbody, tr, td { display: block; width: 100%; }
  tr { border-bottom: 1px solid var(--line); padding: 12px 0; } td { border: 0; padding: 3px 0; } }
"""
    head = "<thead><tr><th>Work</th><th>Result</th><th>How it was measured</th><th>Proof</th></tr></thead>"

    def table(rows: list[tuple[str, str, str, str, str]]) -> str:
        cells = "".join(
            f'<tr><td><b>{a}</b></td><td class="big">{b}<small>{c}</small></td><td>{d}</td><td>{e}</td></tr>'
            for a, b, c, d, e in rows
        )
        return f"<table>{head}<tbody>{cells}</tbody></table>"

    public = [
        ("Text-to-SQL with SFT then GRPO", "54.6%", "execution accuracy; SFT alone 52.8%",
         "BIRD dev, 1,534 questions on unseen databases. McNemar p = 0.008. One training run.",
         f'<a href="{PAGE_URL}">page</a><br><a href="{REPO}">code</a><br><a href="{DATA}">data</a>'),
        ("Learning-to-rank news recommender", "0.80", "NDCG@10; 0.75 on raw clicks",
         "Position-bias correction in a synthetic click simulator, not on real MIND data.",
         f'<a href="{LTR}">code</a>'),
        ("Fraud detection research", "Paper", "WDAE-GAN",
         "Peer-reviewed, Expert Systems with Applications.", f'<a href="{DOI}">DOI</a>'),
    ]
    private = [
        ("Fraud detection in production, Baly.iq", "~200K", "trips scored per day",
         "About $500K a year of prevented losses (estimate) at a 0.8% false-positive rate.", "not public"),
        ("Surge pricing, Baly.iq", "+12%", "active driver supply at peak hours",
         "Switchback A/B test. Request fulfilment rose 7%.", "not public"),
        ("Retrieval system, Talk360", "98%", "faithfulness",
         "Internal evaluation set.", "not public"),
    ]
    prs = "".join(f"<li>{name}: {pr_link(repo, n, t)}</li>" for name, n, repo, t in OPEN_SOURCE)
    jobs = "".join(f"<li>{w}: {r}, {c}</li>" for w, r, c, _ in JOBS)
    writing = "".join(f"<li>{t}, {n}</li>" for _, t, n in SERIES)
    body = f"""<div class="wrap">
<p class="who">Masoud Rezvani &middot; ML engineer &middot; Amsterdam</p>
<h1>Results, and how each one was measured.</h1>
<p class="intro">{INTRO}</p>
{link_row()}
<h2 id="research">Public work</h2><p class="why">You can open the code or the paper.</p>
{table(public)}
<h2>From my jobs</h2><p class="why">Company data, so these cannot be checked from here.</p>
{table(private)}
<h2>Open source</h2><ul>{prs}</ul>
<h2 id="experience">Experience</h2><ul>{jobs}</ul>
<h2 id="writing">Notes</h2><ul>{writing}</ul>
</div>"""
    return page("D Ledger", palette, css, body)


def gallery() -> str:
    """Return an index page showing the four options side by side."""
    options = [
        ("a_journal", "A. Journal", "Writing first, like your third reference."),
        ("b_family", "B. Family", "Same look as your project page."),
        ("c_plain", "C. Plain", "One quiet column."),
        ("d_ledger", "D. Ledger", "Results first, each with its proof."),
    ]
    cells = "".join(
        f'<figure><a href="{f}.html"><img src="../../screenshots/home_{f}.png" alt="{t}"></a>'
        f"<figcaption><b><a href='{f}.html'>{t}</a></b><br>{d}</figcaption></figure>"
        for f, t, d in options
    )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Home page options</title>'
        "<style>body{margin:24px;background:#111;color:#ddd;font:16px/1.5 system-ui}a{color:#9cc3ff}"
        "div{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:20px}"
        "figure{margin:0}img{width:100%;height:520px;object-fit:cover;object-position:top;border:1px solid #333}"
        "</style></head><body><h1>Home page options</h1>"
        '<p>Older project-page mock-ups: <a href="../index.html">the 7 from 16 December</a>.</p>'
        f"<div>{cells}</div></body></html>\n"
    )


def main() -> None:
    """Write the four mock-ups and the gallery next to this script."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    chart = load_chart()
    pages = {
        "a_journal": journal(chart),
        "b_family": family(chart),
        "c_plain": plain(),
        "d_ledger": ledger(),
        "index": gallery(),
    }
    for name, html in pages.items():
        (HERE / f"{name}.html").write_text(html, encoding="utf-8")
        LOG.info("wrote %s.html", name)


if __name__ == "__main__":
    main()
