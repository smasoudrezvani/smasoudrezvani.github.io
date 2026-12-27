# Design lab

Kept in the repository since 2026-12-27. Not part of the website (Jekyll skips folders that start
with `_`), but **visible to anyone on GitHub**, so keep private material out.

| Start here | For |
| --- | --- |
| `PLAYBOOK.md` | Changing the look: animations on or off, new home video, preview on laptop and phone, publishing |
| `RESULTS.md` | What was chosen and why, the three head videos compared, what was checked |
| `prompts/` | The prompts that worked, claude.ai's report, a template for the next video |
| `tools/` | Build the preview, serve it, check every page, check formatting, encode a video |
| `mockups/` | Every template and option shown along the way (open `index.html` files in a browser) |

## History


Made 2026-12-16 in the trl-text2sql-grpo session, to choose a look for research pages and, later,
for redesigning this portfolio site. Open `mockups/index.html` in a browser for the gallery.

## What is here
- `mockups/mvp1..7/index.html`: seven designs of the SAME page (the trl-text2sql-grpo project),
  same real content, so only the design differs. `mockups/build_mvps.py` regenerates them.
  `mockups/vendor/`: the real tufte.css and Distill template.v2.js used by mock-ups 3 and 4.
- `chosen_mvp5_final/`: the page Masoud chose (mock-up 5), as built for the project site
  (dark by default + light/dark switch at the top). Source of truth: the trl-text2sql-grpo repo,
  `site/` + `scripts/build_site.py` + `scripts/site_template.html`.
- `screenshots/`: one PNG per mock-up + final dark/light.

## The seven designs
| # | Source | Look |
|---|---|---|
| 1 | Anthropic `frontend-design` skill (followed its SKILL.md) | Opening screen shows a question turning into SQL and rows; Newsreader serif, cool grey paper |
| 2 | Impeccable-inspired (its published anti-slop rules; the tool itself was NOT run) | Modern technical report, sans-serif, two-column sections |
| 3 | Tufte CSS (real file) | Tufte handout: cream, italic headings, margin notes |
| 4 | Distill template (real script) | distill.pub look: title block, byline, footnotes, appendix |
| 5 | Hugging Face research-article look-alike | Banner, sticky contents sidebar, note boxes. **CHOSEN** for the project page |
| 6 | Recommendation A: research blog (Lil'Log-like) | Source Serif 4 + IBM Plex, one blue accent, side notes |
| 7 | Recommendation B: minimal (Karpathy-like) | One system serif, narrow column, no web fonts |

## Masoud's preferences (2026-12-16)
- Not the typical "Claude artifact" look (no generic cards, gradients, emoji, Tailwind feel).
- Look of a well-known AI research blog / explainer (distill.pub, Lil'Log, HF blog, Anthropic research).
- Chose mock-up 5 (HF research-article look). Wants a light/dark switch at the top, DARK as default.
- All mock-ups were "really good"; keep them as options for the portfolio redesign.

## Skills and tools researched (claude.ai research, checked locally 2026-12-16)
- `frontend-design` (Anthropic, official marketplace `claude-plugins-official`): downloaded on this
  machine, not installed. Install: `/plugin install frontend-design@claude-plugins-official`, then
  `/reload-plugins`. It plans a token system (palette, type, layout) before coding and avoids
  generic defaults; a written brief overrides its defaults.
- Impeccable (github.com/pbakaus/impeccable, third-party): `/impeccable critique|polish|audit`,
  plus `npx impeccable detect <file|url>` (63 deterministic anti-slop rules, no LLM). Third-party
  code: read it before installing. Has optional telemetry (`npx impeccable telemetry off`).
- Avoid for this look: `web-artifacts-builder`, `theme-factory`, `ui-ux-pro-max` (artifact/SaaS look).
- Templates: Tufte CSS, Distill template, HF research-article-template (Astro + MDX), Quarto,
  al-folio (THIS site's theme; it already has a Distill-style post layout).
- `dataviz` skill (installed): rules for charts (colours, light/dark).

## Lessons from building them
- Hand-drawn inline SVG charts must take colours from CSS variables, or dark mode breaks them
  (tufte.css switches to dark with the system theme).
- One-column grids on phones need `grid-template-columns: minmax(0, 1fr)`, or code blocks stretch
  the page.
- Headless Edge screenshots: `msedge --headless=new --window-size=W,H --screenshot=out.png URL`;
  it has a ~500px minimum width, so check phones at 600px or on a real phone.

## Home-page options (2026-12-27)

`mockups/home/index.html`: A Journal, B Family (matches the project page), C Plain, D Ledger.

Regenerate with `python mockups/home/build_home.py`. No choice made yet.

## Animated options (2026-12-27)

Masoud liked B Family (formal, not AI-looking) and asked for memorable motion.

`mockups/motion/index.html`: 1 Attention, 2 Ranked search, 3 Work map, 4 Optimizer race.

Build: `uv run --no-project --with pyyaml python mockups/motion/build_motion.py`. No choice yet.

Content is deferred: redesign with what the site already has, update content later.

## Round two (2026-12-27)

Masoud liked 3 (map, no photo wanted) and 4 (optimizer race) and asked whether each page can have its own background.

Shortlist: `mockups/motion/index.html`: 3, 3A constellation, 3B name-to-map, 4, 4A flow field, 4B terrain, page backgrounds.

Build: `uv run --no-project --with pyyaml python mockups/motion/build_more.py`. No final choice yet.

## Home page: particle head (2026-12-27)

Chosen direction: the home page gets the particle head (`mockups/motion/home.html`); other pages get
3 / 3A / 3B / 4 / 4A / 4B and the page backgrounds.

- `mockups/motion/head/render_head.py` renders the loop (8 s, 1440x1080, 30 fps). Head mesh: MakeHuman
  base mesh, CC0 (`head/mesh/LICENSE.ASSETS.md`). The reference recording is another designer's work: it is
  a style reference only, none of its pixels are used.
- Web files in `head/out/`: AV1 + H.264 at 1440 and 960 wide, plus `poster.webp`.
- Rebuild, from `mockups/motion/head`:
  `uv run --no-project --with numpy --with scipy --with pillow python -I render_head.py --video master.mkv --encode master.mkv`
  (`master.mkv` is a ~300 MB lossless intermediate, safe to delete). `--still 0 2 4` saves test frames.
- Page: `build_more.py` (`hero_head`, `HEAD_CSS`) and `src/head.js`.
- `particle-head-hero/` is another agent's attempt (Claude was asked not to open it while making its own).
- `particle-head-hero - claude.ai/` is the source of the video now on the site. See `RESULTS.md`.
