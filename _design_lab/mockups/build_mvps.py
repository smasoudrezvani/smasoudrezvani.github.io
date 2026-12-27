"""Build 7 design mock-ups of the project page with identical, real content.

Run:  python site_mvps/build_mvps.py   (writes site_mvps/mvp1..7/index.html + site_mvps/index.html)
All numbers come from results/raw (checked 2026-12-16); this file is a throwaway mock-up builder.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

OUT = Path(__file__).resolve().parent

# ---------------------------------------------------------------- content (shared, real)
TITLE = "Teaching a small model to write SQL with reinforcement learning"
SUB = ("LoRA fine-tuning, then GRPO with a reward that runs the SQL, on Ministral 3 3B and the "
       "BIRD benchmark. One rented GPU, USD 11.61.")
AUTHOR = "Masoud Rezvani"
DATE = "December 2026"
REPO = "https://github.com/smasoudrezvani/trl-text2sql-grpo"
DATA = "https://huggingface.co/datasets/smasoudrezvani/trl-text2sql-grpo-bird-dev-results"
BIRD = "https://bird-bench.github.io/"

IDEA = [
    "Text-to-SQL means a language model reads a question in plain English and writes the SQL "
    "query that answers it. The answer can be checked without a human: run the model's query and "
    "the correct query on the same database, and compare the rows.",
    "That check becomes the reward for reinforcement learning. For each question the model writes "
    "four attempts. An attempt that returns the right rows gets reward 1, one that runs but returns "
    "the wrong rows gets 0.1, and one that does not run gets 0. GRPO then pushes the model towards "
    "the attempts that beat the rest of their group.",
]
SETUP = ("First a short supervised fine-tuning (SFT) on 2,412 worked examples, then GRPO on 2,352 "
         "other questions. Every model is tested on BIRD dev: 1,534 questions on 11 databases that "
         "never appear in training.")
RESULTS = [  # label, accuracy, ci low, ci high
    ("Base model", 36.0, 33.7, 38.3),
    ("GRPO only", 49.8, 47.3, 52.3),
    ("SFT", 52.8, 50.3, 55.3),
    ("SFT, then GRPO", 54.6, 52.2, 57.1),
]
RESULT_CAPTION = ("Execution accuracy on BIRD dev (1,534 questions, databases not seen in training), "
                  "with 95% bootstrap intervals. Single training run per model.")
RESULT_TEXT = ("SFT does most of the work: +16.8 points over the base model. GRPO on top adds "
               "+1.8 points. That is small, but a paired test on the same 1,534 questions says it is "
               "unlikely to be luck in the choice of questions (McNemar p = 0.008).")

EX1 = dict(
    q="Please list all the superpowers of 3-D Man.",
    hint="3-D Man refers to superhero_name = '3-D Man'; superpowers refers to power_name",
    schema=("superhero(id, superhero_name, full_name, ...)\n"
            "hero_power(hero_id -> superhero.id, power_id -> superpower.id)\n"
            "superpower(id, power_name)"),
    sql=("SELECT T2.power_name\n"
         "FROM superhero AS T1\n"
         "INNER JOIN hero_power AS T3 ON T1.id = T3.hero_id\n"
         "INNER JOIN superpower AS T2 ON T3.power_id = T2.id\n"
         "WHERE T1.superhero_name = '3-D Man'"),
    rows=["Agility", "Super Strength", "Stamina", "Super Speed"],
    note=("The same rows as the correct query, so the reward is 1. The SFT model alone got this one "
          "wrong: it read power_name from the hero_power table, which has no such column."),
)
EX2 = dict(
    q="Which was the fastest lap for Lewis Hamilton in the 2008 Australian Grand Prix?",
    sql=("SELECT T2.fastestLap\n"
         "FROM races AS T1\n"
         "INNER JOIN results AS T2 ON T1.raceId = T2.raceId\n"
         "INNER JOIN drivers AS T3 ON T2.driverId = T3.driverId\n"
         "WHERE T1.name = 'Australian Grand Prix'\n"
         "  AND T3.forename = 'Lewis' AND T3.surname = 'Hamilton'\n"
         "  AND T2.year = 2008"),
    error="no such column: T2.year",
    gold="39",
    note=("The joins are right, but the year lives in races (T1), not results (T2). One wrong letter, "
          "so the query does not run and the reward is 0. Using the wrong table or column is the most "
          "common error left: 96 of the 123 queries that fail."),
)
LIMITS = [
    "One model size (3B) and one training run per model: the +1.8 is clear for this run, but a "
    "second seed would show whether it repeats.",
    "On a newer, differently written BIRD set (Mini-Dev), every SFT-based model scored below the "
    "base model. Training taught BIRD's own question style.",
    "Execution match can count an answer as right when the rows match by luck.",
]
CREDIT = ("Questions, SQL and databases from the BIRD benchmark (CC BY-SA 4.0). Model: Ministral 3 3B "
          "Instruct by Mistral AI (Apache-2.0). Training with Hugging Face TRL and vLLM.")

KW = r"\b(SELECT|FROM|INNER JOIN|JOIN|ON|WHERE|AND|AS)\b"


def sql_html(sql: str) -> str:
    """Escape SQL and wrap keywords and strings in spans."""
    s = html.escape(sql)
    s = re.sub(r"(&#x27;.*?&#x27;)", r'<span class="str">\1</span>', s)
    return re.sub(KW, r'<span class="kw">\1</span>', s)


def chart_svg(width: int = 620, bar: str = "#9aa3ad", hi: str = "#1f5fad", ink: str = "#1d2126",
              muted: str = "#5d6672", font: str = "inherit", grid: str = "#e2e4e7") -> str:
    """Horizontal bar chart with CI whiskers, 0-60% axis."""
    left, right, row = 130, 60, 34
    plot = width - left - right
    h = row * len(RESULTS) + 34
    x = lambda v: left + plot * v / 60  # noqa: E731
    out = [f'<svg viewBox="0 0 {width} {h}" width="100%" role="img" '
           f'aria-label="Bar chart of execution accuracy" style="font-family:{font}">']
    for t in (0, 20, 40, 60):
        out.append(f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="6" y2="{h - 24}" stroke="{grid}"/>')
        out.append(f'<text x="{x(t):.1f}" y="{h - 8}" font-size="12" fill="{muted}" '
                   f'text-anchor="middle">{t}%</text>')
    for i, (lab, acc, lo, hi_) in enumerate(RESULTS):
        y = 10 + i * row
        col = hi if i == len(RESULTS) - 1 else bar
        out.append(f'<text x="{left - 10}" y="{y + 15}" font-size="14" fill="{ink}" '
                   f'text-anchor="end">{lab}</text>')
        out.append(f'<rect x="{left}" y="{y + 3}" width="{x(acc) - left:.1f}" height="16" fill="{col}"/>')
        out.append(f'<line x1="{x(lo):.1f}" x2="{x(hi_):.1f}" y1="{y + 11}" y2="{y + 11}" '
                   f'stroke="{ink}" stroke-width="1.2"/>')
        for v in (lo, hi_):
            out.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{y + 7}" y2="{y + 15}" '
                       f'stroke="{ink}" stroke-width="1.2"/>')
        out.append(f'<text x="{x(hi_) + 6:.1f}" y="{y + 15}" font-size="13" fill="{ink}">{acc:.1f}%</text>')
    out.append("</svg>")
    return "".join(out)


def rows_table(rows: list[str], head: str = "power_name") -> str:
    """Small result table."""
    body = "".join(f"<tr><td>{html.escape(r)}</td></tr>" for r in rows)
    return f'<table class="res"><thead><tr><th>{head}</th></tr></thead><tbody>{body}</tbody></table>'


def p(texts: list[str]) -> str:
    """Paragraphs."""
    return "".join(f"<p>{html.escape(t)}</p>" for t in texts)


def lim() -> str:
    """Limits as a list."""
    return "<ul>" + "".join(f"<li>{html.escape(t)}</li>" for t in LIMITS) + "</ul>"


FONTS = "https://fonts.googleapis.com/css2?family="


def page(title: str, head: str, body: str) -> str:
    """Wrap a page."""
    return (f"<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            f"<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            f"<title>{html.escape(title)}</title>{head}</head><body>{body}</body></html>")


# ---------------------------------------------------------------- MVP 1: frontend-design
def mvp1() -> str:
    """Skill-led design: the hero is the translation question -> SQL -> rows."""
    css = """
:root{--paper:#f3f6f7;--ink:#17222e;--soft:#53606d;--line:#d5dde2;--blue:#24508c;--ok:#2d7a57;--bad:#b03a2e;--code:#e8eef1}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:18px/1.62 'Newsreader',Georgia,serif}
a{color:var(--blue)}a:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.hero{padding:9vh 6vw 6vh;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr);gap:5vw;align-items:start;border-bottom:1px solid var(--line)}
.hero h1{font-size:clamp(34px,4.4vw,58px);line-height:1.06;font-weight:500;letter-spacing:-.01em;margin:0 0 .5em}
.hero .lede{font-size:21px;color:var(--soft);max-width:30em}
.byline{font-size:16px;color:var(--soft);margin-top:2em}
.translate{background:#fff;border:1px solid var(--line);padding:26px 28px}
.translate .ask{font-size:26px;line-height:1.25;margin:0 0 18px}
.translate pre{margin:0 0 18px;background:var(--code);padding:14px 16px;font:14.5px/1.55 'JetBrains Mono',monospace;overflow:auto}
.kw{color:var(--blue);font-weight:600}.str{color:var(--ok)}
.translate .out{display:flex;gap:10px;flex-wrap:wrap;margin:0}
.translate .out span{border:1px solid var(--ok);color:var(--ok);padding:2px 10px;font-size:16px}
.translate .verdict{margin:16px 0 0;color:var(--ok);font-size:17px}
main{max-width:720px;margin:0 auto;padding:2vh 24px 12vh}
h2{font-size:30px;font-weight:500;margin:2.4em 0 .5em;line-height:1.2}
figure{margin:2em 0}figcaption{font-size:15px;color:var(--soft);margin-top:.6em}
.ex{border-left:3px solid var(--bad);padding-left:22px;margin:2em 0}
.ex .ask{font-size:22px;line-height:1.3;margin:0 0 .6em}
.ex pre{background:var(--code);padding:14px 16px;font:14.5px/1.55 'JetBrains Mono',monospace;overflow:auto;margin:0 0 .8em}
.err{color:var(--bad)}.err code{font-family:'JetBrains Mono',monospace;font-size:15px}
footer{max-width:720px;margin:0 auto;padding:0 24px 8vh;font-size:15px;color:var(--soft)}
@media (max-width:860px){.hero{grid-template-columns:1fr}}
"""
    head = (f'<link rel="stylesheet" href="{FONTS}Newsreader:opsz,wght@6..72,400;6..72,500&family='
            f'JetBrains+Mono:wght@400;600&display=swap"><style>{css}</style>')
    body = f"""
<header class="hero">
  <div><h1>{TITLE}</h1><p class="lede">{SUB}</p>
  <p class="byline">{AUTHOR}, {DATE}. <a href="{REPO}">Code</a>, <a href="{DATA}">results</a>, <a href="{BIRD}">BIRD benchmark</a>.</p></div>
  <div class="translate" aria-label="Example: a question becomes a query">
    <p class="ask">{EX1['q']}</p>
    <pre><code>{sql_html(EX1['sql'])}</code></pre>
    <p class="out">{''.join(f'<span>{r}</span>' for r in EX1['rows'])}</p>
    <p class="verdict">Same rows as the correct query. Reward 1.</p>
  </div>
</header>
<main>
<h2>The idea</h2>{p(IDEA)}<p>{SETUP}</p>
<h2>What training did</h2>
<figure>{chart_svg(bar='#a9b6c0', hi='#24508c', ink='#17222e', muted='#53606d', grid='#d5dde2')}<figcaption>{RESULT_CAPTION}</figcaption></figure>
<p>{RESULT_TEXT}</p>
<h2>The example above, and one it gets wrong</h2>
<p>{html.escape(EX1['note'])}</p>
<div class="ex"><p class="ask">{EX2['q']}</p><pre><code>{sql_html(EX2['sql'])}</code></pre>
<p class="err">Reward 0. The query fails: <code>{EX2['error']}</code></p><p>{html.escape(EX2['note'])}</p></div>
<h2>Limits</h2>{lim()}
</main>
<footer>{CREDIT}</footer>"""
    return page(TITLE, head, body)


# ---------------------------------------------------------------- MVP 2: Impeccable-inspired
def mvp2() -> str:
    """Product-quality technical report: sans-led, strong hierarchy, generous spacing."""
    css = """
:root{--bg:#ffffff;--ink:#16181d;--soft:#5b6270;--line:#e4e6ea;--acc:#0f6b62;--ok:#1d7a4a;--bad:#b4342a;--code:#f5f6f8}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 'Atkinson Hyperlegible',system-ui,sans-serif}
a{color:var(--acc);text-underline-offset:3px}
.wrap{max-width:1080px;margin:0 auto;padding:0 32px}
header{padding:88px 0 56px}
h1{font:600 clamp(32px,4vw,52px)/1.08 'Bricolage Grotesque',sans-serif;letter-spacing:-.02em;max-width:16em;margin:0 0 20px}
.lede{font-size:20px;color:var(--soft);max-width:36em;margin:0}
.meta{margin-top:28px;font-size:15px;color:var(--soft)}.meta a{margin-right:18px}
.split{display:grid;grid-template-columns:5fr 6fr;gap:56px;padding:48px 0;border-top:1px solid var(--line)}
h2{font:600 26px/1.2 'Bricolage Grotesque',sans-serif;margin:0 0 14px}
p{margin:0 0 1em;max-width:38em}
figure{margin:0}figcaption{font-size:14px;color:var(--soft);margin-top:10px}
.ex{display:grid;grid-template-columns:1fr 1fr;gap:28px;padding:48px 0;border-top:1px solid var(--line)}
.case h3{font:600 15px/1.3 'Bricolage Grotesque',sans-serif;margin:0 0 10px}
.case.ok h3{color:var(--ok)}.case.bad h3{color:var(--bad)}
.q{font-size:19px;line-height:1.4;margin-bottom:14px}
pre{background:var(--code);border-radius:8px;padding:14px 16px;font:14px/1.55 'Fira Code',monospace;overflow:auto;margin:0 0 12px}
.kw{color:#0f6b62;font-weight:600}.str{color:#7a4b00}
.res{border-collapse:collapse;font:14px 'Fira Code',monospace;margin-bottom:12px}.res th,.res td{text-align:left;padding:4px 14px 4px 0;border-bottom:1px solid var(--line)}
.small{font-size:15px;color:var(--soft)}
footer{border-top:1px solid var(--line);padding:32px 0 64px;font-size:14px;color:var(--soft)}
@media (max-width:860px){.split,.ex{grid-template-columns:1fr}}
"""
    head = (f'<link rel="stylesheet" href="{FONTS}Atkinson+Hyperlegible:wght@400;700&family=Bricolage+Grotesque:'
            f'opsz,wght@12..96,600&family=Fira+Code:wght@400;600&display=swap"><style>{css}</style>')
    body = f"""
<div class="wrap">
<header><h1>{TITLE}</h1><p class="lede">{SUB}</p>
<p class="meta">{AUTHOR}, {DATE}<br><a href="{REPO}">Code on GitHub</a><a href="{DATA}">Per-question results</a><a href="{BIRD}">BIRD benchmark</a></p></header>
<section class="split"><div><h2>The idea</h2>{p(IDEA)}<p>{SETUP}</p></div>
<div><figure>{chart_svg(width=560, bar='#c3c8cf', hi='#0f6b62', ink='#16181d', muted='#5b6270', grid='#e4e6ea')}<figcaption>{RESULT_CAPTION}</figcaption></figure><p class="small" style="margin-top:16px">{RESULT_TEXT}</p></div></section>
<section class="ex">
<div class="case ok"><h3>Reward 1: the query returns the right rows</h3><p class="q">{EX1['q']}</p><pre><code>{sql_html(EX1['sql'])}</code></pre>{rows_table(EX1['rows'])}<p class="small">{html.escape(EX1['note'])}</p></div>
<div class="case bad"><h3>Reward 0: the query does not run</h3><p class="q">{EX2['q']}</p><pre><code>{sql_html(EX2['sql'])}</code></pre><p class="small">Error: <code>{EX2['error']}</code></p><p class="small">{html.escape(EX2['note'])}</p></div>
</section>
<section class="split"><div><h2>Limits</h2></div><div>{lim()}</div></section>
<footer>{CREDIT}</footer></div>"""
    return page(TITLE, head, body)


# ---------------------------------------------------------------- MVP 3: Tufte CSS (real file)
def mvp3() -> str:
    """Tufte CSS with sidenotes and margin notes."""
    head = ('<link rel="stylesheet" href="../vendor/tufte/tufte.css"><style>'
            "pre.code{font-size:0.95rem;line-height:1.5;background:#f6f3e9;padding:0.8rem 1rem;width:55%;overflow:auto}"
            ".kw{font-weight:bold}.str{color:#555}.res{font-size:1rem;border-collapse:collapse}"
            ".res td,.res th{padding:0 1.5rem 0 0;text-align:left}.bad{color:#9b1c1c}"
            "@media (max-width:760px){pre.code{width:100%}}"
            "@media (prefers-color-scheme: dark){body{background-color:#fffff8;color:#111}a:link,a:visited{color:#111}}</style>")
    body = f"""
<article>
<h1>{TITLE}</h1>
<p class="subtitle">{SUB}</p>
<p>{AUTHOR}, {DATE}. <a href="{REPO}">Code</a>, <a href="{DATA}">results</a>.</p>
<section><h2>The idea</h2>
<p>{IDEA[0]}<label for="sn1" class="margin-toggle sidenote-number"></label><input type="checkbox" id="sn1" class="margin-toggle"/><span class="sidenote">This is called execution match. The benchmark is <a href="{BIRD}">BIRD</a>, which has real databases with messy names and values.</span></p>
<p>{IDEA[1]}</p><p>{SETUP}</p></section>
<section><h2>What training did</h2>
<figure class="fullwidth">{chart_svg(width=760, bar='#999', hi='#111', ink='#111', muted='#555', grid='#ddd', font="et-book, Palatino, serif")}</figure>
<p><label for="mn1" class="margin-toggle">&#8853;</label><input type="checkbox" id="mn1" class="margin-toggle"/><span class="marginnote">{RESULT_CAPTION}</span>{RESULT_TEXT}</p></section>
<section><h2>A question it gets right</h2>
<p><em>{EX1['q']}</em><label for="sn2" class="margin-toggle sidenote-number"></label><input type="checkbox" id="sn2" class="margin-toggle"/><span class="sidenote">Hint given with the question: {html.escape(EX1['hint'])}.</span></p>
<pre class="code"><code>{sql_html(EX1['sql'])}</code></pre>
{rows_table(EX1['rows'])}
<p>{html.escape(EX1['note'])}</p></section>
<section><h2>A question it gets wrong</h2>
<p><em>{EX2['q']}</em></p>
<pre class="code"><code>{sql_html(EX2['sql'])}</code></pre>
<p class="bad">Reward 0: <code>{EX2['error']}</code><label for="sn3" class="margin-toggle sidenote-number"></label><input type="checkbox" id="sn3" class="margin-toggle"/><span class="sidenote">The correct query returns 39.</span></p>
<p>{html.escape(EX2['note'])}</p></section>
<section><h2>Limits</h2>{lim()}<p>{CREDIT}</p></section>
</article>"""
    return page(TITLE, head, body)


# ---------------------------------------------------------------- MVP 4: Distill template (real file)
def mvp4() -> str:
    """The real Distill template (template.v2.js)."""
    fm = ('{"title": "%s", "description": "%s", "authors": [{"author": "%s", "authorURL": "%s"}], '
          '"katex": {"delimiters": [{"left": "$", "right": "$", "display": false}]}}' % (TITLE, SUB, AUTHOR, REPO))
    head = ('<script src="../vendor/distill/template.v2.js"></script><style>'
            ".kw{font-weight:600;color:#1a4b8c}.str{color:#2e7d4f}"
            "pre.sql{background:#f7f7f7;padding:12px 14px;font-size:13px;line-height:1.5;overflow:auto;border-left:3px solid #ccc}"
            "pre.sql.ok{border-left-color:#2e7d4f}pre.sql.bad{border-left-color:#b3261e}"
            ".res{font-size:13px}.res td,.res th{padding:2px 16px 2px 0}</style>")
    body = f"""
<d-front-matter><script type="text/json">{fm}</script></d-front-matter>
<d-title><h1>{TITLE}</h1><p>{SUB}</p></d-title>
<d-byline></d-byline>
<d-article>
<h2>The idea</h2>{p(IDEA)}<p>{SETUP}<d-footnote>The two training halves never share a question; the 11 test databases never appear in training.</d-footnote></p>
<h2>What training did</h2>
<figure class="l-body">{chart_svg(width=640, bar='#b7b7b7', hi='#1a4b8c', ink='#222', muted='#666', grid='#e5e5e5')}<figcaption>{RESULT_CAPTION}</figcaption></figure>
<p>{RESULT_TEXT}</p>
<h2>A question it gets right</h2>
<p><em>{EX1['q']}</em></p><pre class="sql ok"><code>{sql_html(EX1['sql'])}</code></pre>{rows_table(EX1['rows'])}
<p>Reward 1. {html.escape(EX1['note'])}</p>
<h2>A question it gets wrong</h2>
<p><em>{EX2['q']}</em></p><pre class="sql bad"><code>{sql_html(EX2['sql'])}</code></pre>
<p>Reward 0: the query fails with <code>{EX2['error']}</code>. {html.escape(EX2['note'])}</p>
<h2>Limits</h2>{lim()}
</d-article>
<d-appendix><h3>Credits</h3><p>{CREDIT}</p><h3>Links</h3><p><a href="{REPO}">Code</a>, <a href="{DATA}">per-question results</a>.</p></d-appendix>"""
    return page(TITLE, head, body)


# ---------------------------------------------------------------- MVP 5: HF research-article style (approximation)
def mvp5() -> str:
    """Hugging Face research-article look: sticky contents, sans type, note boxes."""
    css = """
:root{--ink:#1f2328;--soft:#59636e;--line:#e5e7eb;--acc:#ff9d00;--blue:#2563eb;--ok:#15803d;--bad:#b91c1c}
*{box-sizing:border-box}body{margin:0;color:var(--ink);font:17px/1.7 'Source Sans 3',sans-serif;background:#fff}
a{color:var(--blue)}
.banner{padding:72px 24px 40px;text-align:center;border-bottom:1px solid var(--line);background:linear-gradient(#fffaf0,#fff)}
.banner h1{font:700 clamp(30px,3.6vw,46px)/1.15 'Source Sans 3',sans-serif;max-width:20em;margin:0 auto 14px}
.banner p{color:var(--soft);max-width:40em;margin:0 auto}
.authors{margin-top:22px;font-size:15px}
.layout{display:grid;grid-template-columns:220px minmax(0,700px);gap:48px;justify-content:center;padding:48px 24px}
nav{position:sticky;top:24px;align-self:start;font-size:14px;border-left:2px solid var(--line);padding-left:14px}
nav b{display:block;margin-bottom:8px}nav a{display:block;color:var(--soft);text-decoration:none;padding:2px 0}
h2{font-size:26px;margin:1.6em 0 .4em}
.note{border:1px solid var(--line);border-left:4px solid var(--acc);padding:12px 16px;background:#fffdf7;font-size:16px;margin:1.2em 0}
pre{background:#f6f8fa;border:1px solid var(--line);border-radius:6px;padding:12px 14px;font:14px/1.55 'Source Code Pro',monospace;overflow:auto}
.kw{color:#cf222e}.str{color:#0a3069}
.res{border-collapse:collapse;font:14px 'Source Code Pro',monospace}.res td,.res th{border:1px solid var(--line);padding:4px 10px;text-align:left}
.tag{font-weight:700}.ok .tag{color:var(--ok)}.bad .tag{color:var(--bad)}
figcaption{font-size:14px;color:var(--soft)}
@media (max-width:900px){.layout{grid-template-columns:1fr}nav{display:none}}
"""
    head = (f'<link rel="stylesheet" href="{FONTS}Source+Sans+3:wght@400;700&family=Source+Code+Pro&display=swap">'
            f"<style>{css}</style>")
    body = f"""
<header class="banner"><h1>{TITLE}</h1><p>{SUB}</p>
<p class="authors">{AUTHOR}<br>{DATE} &nbsp; <a href="{REPO}">Code</a> &nbsp; <a href="{DATA}">Dataset</a></p></header>
<div class="layout"><nav><b>Contents</b><a href="#idea">The idea</a><a href="#results">Results</a><a href="#examples">Two examples</a><a href="#limits">Limits</a></nav>
<main>
<h2 id="idea">The idea</h2>{p(IDEA)}<div class="note">{SETUP}</div>
<h2 id="results">Results</h2><figure>{chart_svg(width=680, bar='#cbd5e1', hi='#ff9d00', ink='#1f2328', muted='#59636e', grid='#e5e7eb')}<figcaption>{RESULT_CAPTION}</figcaption></figure><p>{RESULT_TEXT}</p>
<h2 id="examples">Two examples</h2>
<div class="ok"><p><span class="tag">Reward 1.</span> <em>{EX1['q']}</em></p><pre><code>{sql_html(EX1['sql'])}</code></pre>{rows_table(EX1['rows'])}<p>{html.escape(EX1['note'])}</p></div>
<div class="bad"><p><span class="tag">Reward 0.</span> <em>{EX2['q']}</em></p><pre><code>{sql_html(EX2['sql'])}</code></pre><p>Error: <code>{EX2['error']}</code>. {html.escape(EX2['note'])}</p></div>
<h2 id="limits">Limits</h2>{lim()}<div class="note">{CREDIT}</div>
</main></div>"""
    return page(TITLE, head, body)


# ---------------------------------------------------------------- MVP 6: recommendation A (Lil'Log-like brief)
def mvp6() -> str:
    """The corrected claude.ai brief: Source Serif 4 + Plex, one accent, sidenotes."""
    css = """
:root{--paper:#fdfdfb;--ink:#1d2126;--muted:#5d6672;--rule:#e2e4e7;--code:#f4f5f6;--accent:#1f5fad;--pass:#1e7a4c;--fail:#b3261e}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:19px/1.6 'Source Serif 4',Georgia,serif}
a{color:var(--accent)}
.col{max-width:680px;margin:0 auto;padding:0 24px;position:relative}
header{padding:12vh 0 4vh}h1{font-size:40px;line-height:1.15;font-weight:600;margin:0 0 .4em}
.sub{font-size:21px;color:var(--muted);margin:0 0 1em}
.by{font:15px/1.5 'IBM Plex Sans',sans-serif;color:var(--muted)}.by a{margin-left:.8em}
h2{font-size:26px;font-weight:600;margin:4rem 0 .6rem}
.side{font:14px/1.45 'IBM Plex Sans',sans-serif;color:var(--muted)}
@media (min-width:1200px){.side{position:absolute;right:-250px;width:220px;margin-top:-4.2em}}
@media (max-width:1199px){.side{display:block;border-left:2px solid var(--rule);padding-left:10px;margin:.4em 0 1em}}
figure{margin:2rem -110px}@media (max-width:920px){figure{margin:2rem 0}}
figcaption,.label{font:15px/1.45 'IBM Plex Sans',sans-serif;color:var(--muted)}
figcaption b{color:var(--ink);font-weight:500}
.ex{border-left:3px solid var(--pass);padding:0 0 0 22px;margin:2.4rem 0}.ex.fail{border-left:3px dashed var(--fail)}
.ex .q{font-size:21px;margin:.2em 0 1em}
.label{display:block;margin:1em 0 .3em}
pre{background:var(--code);border:1px solid var(--rule);border-radius:4px;padding:12px 14px;font:15px/1.5 'IBM Plex Mono',monospace;overflow:auto;margin:0}
.kw{font-weight:600}.str{color:var(--pass)}
.res{border-collapse:collapse;font:15px 'IBM Plex Mono',monospace;border-top:1px solid var(--ink);border-bottom:1px solid var(--ink)}
.res th{font-weight:500;border-bottom:1px solid var(--rule);text-align:left;padding:4px 18px 4px 0}.res td{padding:3px 18px 3px 0}
.reward{font:16px/1.5 'IBM Plex Sans',sans-serif;margin-top:1em}.pass{color:var(--pass)}.fail-t{color:var(--fail)}
code.e{font-family:'IBM Plex Mono',monospace;font-size:15px}
footer{margin:5rem 0 8rem;font:15px/1.5 'IBM Plex Sans',sans-serif;color:var(--muted)}
"""
    head = (f'<link rel="stylesheet" href="{FONTS}Source+Serif+4:opsz,wght@8..60,400;8..60,600&family='
            f'IBM+Plex+Sans:wght@400;500&family=IBM+Plex+Mono:wght@400;600&display=swap"><style>{css}</style>')
    body = f"""
<div class="col">
<header><h1>{TITLE}</h1><p class="sub">{SUB}</p><p class="by">{AUTHOR}, {DATE}<a href="{REPO}">Code</a><a href="{DATA}">Dataset</a><a href="{BIRD}">BIRD</a></p></header>
<h2>The idea</h2><p>{IDEA[0]}</p><span class="side">This check is called execution match. It needs no human grader and no reward model.</span><p>{IDEA[1]}</p><p>{SETUP}</p>
<h2>Results</h2>
<figure>{chart_svg(width=900, bar='#c9ced5', hi='#1f5fad', ink='#1d2126', muted='#5d6672', grid='#e2e4e7', font="'IBM Plex Sans',sans-serif")}<figcaption><b>Figure 1. Fine-tuning does most of the work; GRPO adds a small gain on top.</b> {RESULT_CAPTION}</figcaption></figure>
<p>{RESULT_TEXT}</p>
<h2>Two worked examples</h2>
<div class="ex"><span class="label">Question</span><p class="q">{EX1['q']}</p><span class="label">Generated SQL</span><pre><code>{sql_html(EX1['sql'])}</code></pre>
<span class="label">Execution result</span>{rows_table(EX1['rows'])}<p class="reward pass">Reward 1. The rows match the correct query.</p><p>{html.escape(EX1['note'])}</p></div>
<div class="ex fail"><span class="label">Question</span><p class="q">{EX2['q']}</p><span class="label">Generated SQL</span><pre><code>{sql_html(EX2['sql'])}</code></pre>
<p class="reward fail-t">Reward 0. The query fails: <code class="e">{EX2['error']}</code></p><p>{html.escape(EX2['note'])}</p></div>
<h2>Limits</h2>{lim()}
<footer>{CREDIT}</footer></div>"""
    return page(TITLE, head, body)


# ---------------------------------------------------------------- MVP 7: recommendation B (minimal, Karpathy-like)
def mvp7() -> str:
    """Very plain: one serif, narrow column, almost no styling. Fast and timeless."""
    css = """
body{margin:0;background:#fff;color:#222;font:18px/1.65 Charter,'Bitstream Charter','Sitka Text',Cambria,Georgia,serif}
main{max-width:640px;margin:0 auto;padding:64px 22px 96px}
h1{font-size:30px;line-height:1.25;margin:0 0 .3em;font-weight:700}
.sub{color:#555;margin:0}.by{color:#777;font-size:16px;margin:.6em 0 2.6em}
h2{font-size:21px;margin:2.4em 0 .4em}
a{color:#0b57d0}
pre{background:#f6f6f6;padding:10px 12px;font:14px/1.5 Menlo,Consolas,monospace;overflow:auto}
.kw{font-weight:bold}.str{color:#444}
.res{font:14px Menlo,Consolas,monospace;border-collapse:collapse}.res td,.res th{padding:1px 18px 1px 0;text-align:left}
figure{margin:1.6em 0}figcaption{font-size:15px;color:#666}
.ok{color:#1b6e3c}.bad{color:#a11d1d}
hr{border:0;border-top:1px solid #ddd;margin:3em 0 1em}footer{font-size:15px;color:#777}
"""
    body = f"""
<main><h1>{TITLE}</h1><p class="sub">{SUB}</p><p class="by">{AUTHOR}, {DATE}. <a href="{REPO}">code</a> / <a href="{DATA}">results</a></p>
<h2>The idea</h2>{p(IDEA)}<p>{SETUP}</p>
<h2>Results</h2><figure>{chart_svg(width=620, bar='#bbb', hi='#0b57d0', ink='#222', muted='#777', grid='#eee')}<figcaption>{RESULT_CAPTION}</figcaption></figure><p>{RESULT_TEXT}</p>
<h2>A question it gets right</h2><p><i>{EX1['q']}</i></p><pre><code>{sql_html(EX1['sql'])}</code></pre>{rows_table(EX1['rows'])}<p class="ok">Reward 1.</p><p>{html.escape(EX1['note'])}</p>
<h2>A question it gets wrong</h2><p><i>{EX2['q']}</i></p><pre><code>{sql_html(EX2['sql'])}</code></pre><p class="bad">Reward 0: {EX2['error']}</p><p>{html.escape(EX2['note'])}</p>
<h2>Limits</h2>{lim()}<hr><footer>{CREDIT}</footer></main>"""
    return page(TITLE, f"<style>{css}</style>", body)


MVPS = [
    ("mvp1", "1. frontend-design skill", "Followed Anthropic's frontend-design skill: the hero shows a question turning into SQL and its rows; one serif (Newsreader) + mono for SQL; cool grey paper, ink blue.", mvp1),
    ("mvp2", "2. Impeccable-inspired", "A polished technical report following Impeccable's published anti-slop rules (I did not run the tool): sans-led (Bricolage + Atkinson), two-column sections, examples side by side.", mvp2),
    ("mvp3", "3. Template: Tufte CSS", "The real tufte.css file: Tufte handout style, sidenotes and margin notes, cream page.", mvp3),
    ("mvp4", "4. Template: Distill", "The real Distill template script (distill.pub look): title block, byline, footnotes, appendix.", mvp4),
    ("mvp5", "5. Template: HF research article (look-alike)", "Approximation of the Hugging Face research-article look: banner, sticky contents, note boxes. The real template needs an Astro/Node build.", mvp5),
    ("mvp6", "6. My recommendation A: research blog (Lil'Log-like)", "The corrected claude.ai brief: Source Serif 4 + IBM Plex, one blue accent, side notes, captioned figures, reward borders (solid = 1, dashed = 0).", mvp6),
    ("mvp7", "7. My recommendation B: minimal (Karpathy-like)", "Almost no design: one system serif, narrow column, no web fonts. Loads instantly, never looks dated.", mvp7),
]


def main() -> None:
    """Write all pages and the gallery."""
    for slug, _, _, fn in MVPS:
        d = OUT / slug
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(fn(), encoding="utf-8")
    items = "".join(f'<li><a href="{s}/index.html">{html.escape(t)}</a><br><span>{html.escape(d)}</span></li>'
                    for s, t, d, _ in MVPS)
    gallery = page("Design mock-ups", "<style>body{font:17px/1.55 Georgia,serif;max-width:760px;margin:48px auto;padding:0 20px}"
                   "li{margin:0 0 18px}span{color:#555;font-size:15px}</style>",
                   f"<h1>Seven design mock-ups, same content</h1><p>Open each and pick one. All numbers are real.</p><ol style='list-style:none;padding:0'>{items}</ol>")
    (OUT / "index.html").write_text(gallery, encoding="utf-8")
    print("wrote", len(MVPS), "pages")


if __name__ == "__main__":
    main()
