# Site Knowledge Base — smasoudrezvani.github.io

You are helping Masoud Rezvaninejad maintain his personal academic website.
Load this full context before taking any action on the site.

---

## Tech Stack

- **Theme:** al-folio (Jekyll) — responsive academic theme
- **Hosting:** GitHub Pages (source: `main`; the built site is served from `gh-pages`), https://smasoudrezvani.github.io
- **Preview:** `_design_lab/tools/build_preview.py`, then `_design_lab/preview.cmd` (laptop) or `preview_phone.cmd`
  (phone). Docker (`docker compose up`, port 8080) is not on PATH on Masoud's laptop.
- **Formatter:** Prettier — must pass before every commit (`_design_lab/tools/check_format.py`)
- **Social icons:** jekyll-socials plugin v0.0.6 — config in `_data/socials.yml`

---

## Key Files & Directories

| Path                                 | Purpose                                                                   |
| ------------------------------------ | ------------------------------------------------------------------------- |
| `_config.yml`                        | Global Jekyll config (url, baseurl, plugins)                              |
| `_data/socials.yml`                  | Social media links (CV, email, LinkedIn, Scholar, GitHub)                 |
| `_data/series.yml`                   | Series metadata (id, title, subtitle, description, icon, url)             |
| `_data/papers.yml`                   | Paper Trail: the paper list (see Common Tasks to add one)                 |
| `_pages/`                            | All static pages (about, notes, publications, projects, cv, series pages) |
| `_posts/`                            | All blog posts — filename format `YYYY-MM-DD-Title.md`                    |
| `_includes/`                         | Liquid partials (header.liquid, footer.liquid, etc.)                      |
| `assets/json/resume.json`            | CV data in JSONResume format — source of truth for the CV page            |
| `assets/pdf/Masoud_Rezvani_*_CV.pdf` | The two CV downloads, ML Engineer and Research: plain files, no phone     |
| `bin/update_scholar_citations.py`    | Fetches Google Scholar citation counts; requires `pyyaml` and `scholarly` |
| `requirements.txt`                   | Python deps: `nbconvert pyyaml rendercv[full] scholarly`                  |

---

## Navigation Bar

| Title       | File                     | nav_order            |
| ----------- | ------------------------ | -------------------- |
| Home        | `_pages/about.md`        | (home, permalink: /) |
| Research    | `_pages/publications.md` | 1                    |
| Projects    | `_pages/projects.md`     | 2                    |
| Blog        | `_pages/notes.md`        | 3                    |
| Paper Trail | `_pages/papers.md`       | 4                    |
| CV          | `_pages/cv.md`           | 5                    |

Paper Trail is the reading list (URL stays `/reading-list/`). Masoud wants it in the menu: it shows that
he reads academic papers. Never take it, or another tab, out of the menu without asking him.
Series pages (`nav: false`) live under `/notes/<series-id>/`.

---

## Look and design (read before any visual change)

Redesigned December 2026. **Read `_design_lab/PLAYBOOK.md` first**: it has the commands. `_design_lab/RESULTS.md`
records what was tried and why; `_design_lab/prompts/` holds the prompts for making videos.

| Masoud wants                         | Do                                                                   |
| ------------------------------------ | -------------------------------------------------------------------- |
| The simple design for a while        | `enabled: false` in `_data/hero.yml` (and `true` to bring it back)   |
| A different or no header on one page | Change or delete `hero:` in its front matter                         |
| Other header text or drifting topics | `_data/hero.yml`                                                     |
| A new home video                     | PLAYBOOK section 4: get a clip, `tools/encode_hero.py`, set `video:` |
| The look from before the redesign    | PLAYBOOK section 1                                                   |

His preferences: formal, not an "AI-generated" look, something memorable that moves, dark by default with a
light switch. When he asks for a new look, show options or stills and let him choose before building.
Work on a branch, preview, and **wait for his OK before pushing or merging**. `_design_lab/` is public on
GitHub (not on the website): no private material, no other designers' files.

**Publishing:** pull request → wait for Deploy site (build only), Prettier and CodeQL to be green (`main` is
unprotected, so GitHub will not stop a red merge) → `gh pr merge --merge` → wait for Deploy site and pages
build → check the live site. Never run Deploy site by hand on a branch: it publishes that branch.

---

## A round of updates (how December 2026 was done)

1. Read Masoud's list page by page. For facts, use his records, not the old page text: `/cv_assistance` for
   job titles and bullets, `/career-strategy` for header keywords and positioning.
2. Check anything public live on the day: `gh pr view` for pull requests and issues, the repo for "is it built".
3. Branch from an updated `main`, edit, then `check_format.py`, `build_preview.py`, `check_site.py`.
4. Look at screenshots yourself (desktop and phone) before saying it works.
5. Tell him what changed and what to check, and ask before merging. A yes covers that change only.
6. Publish (below), then open the live pages in a browser. The live scripts are minified, so check what they
   draw, not their source. Ask him to reload with Ctrl+F5.

---

## Headers, one per page

Masoud's rule: **every page has its own animation, with words from that page's content.** Never reuse the same
graph on two pages. Offer something unusual, not a particle field with generic labels.

| Page        | `hero:`    | What it shows                                     | Words and data                                   |
| ----------- | ---------- | ------------------------------------------------- | ------------------------------------------------ |
| Home        | `video`    | Particle head with drifting topics                | `topics` in `_data/hero.yml` (up to 9)           |
| Blog        | `blog`     | A book; each page turn releases one series' terms | `blog` in `_data/hero.yml`                       |
| Projects    | `projects` | One working panel per project                     | `short_title`, `tags_line` in each `_projects`   |
| Research    | `terrain`  | Loss surface with Muon and AdamW                  | `captions` in `_data/hero.yml`                   |
| Paper Trail | `reading`  | Sheets come off a year timeline, note highlighted | `title`, `why`, `year`, `status` in `papers.yml` |

- Drawn headers live in `assets/js/hero/scenes.js`; `_includes/hero/scene.liquid` and `page-data.liquid` feed
  them. A new one needs: a scene object, its name in both `scene.liquid` and the `current` list, a caption.
- A new series, project or post topic means updating its header words or panel too. A new project needs a
  panel drawing in `scenes.js` under its file name.
- Show only real figures. Do not animate a number through values that never happened.
- Home topics follow his career plan: LLM post-training, inference and serving (vLLM), RL with GRPO, reward
  design, evaluation, Muon, text-to-SQL, agents, open source.
- For a video instead, write a claude.ai prompt in `_design_lab/prompts/` (04 is the template; 05 is Blog,
  06 is Projects). Ask for no text in the video: the site draws the words. The video header only works on the
  home page today, so a second one needs per-page video and text in `_includes/hero/head.liquid`.

---

## Home Page (`_pages/about.md`)

The video header sits above the text; its intro and status line are in `_data/hero.yml`. `seo_title` sets the
browser tab title.

Identity, used everywhere: "ML Engineer working on LLM post-training and evaluation".

Structure: the intro lives only in the header (`_data/hero.yml`); then "Selected work", which also holds the
news (open source with issue and pull request links, projects, paper), then latest posts and selected
publications. He dislikes repeated text. The intro says he was a data scientist and ML engineer for 5+ years
and now wants to work on LLMs, without listing projects.

Rules for every line:

- Only facts in Masoud's CVs and project repos, and check the repo before claiming something is built.
- No em dashes. Short, plain sentences.
- trl-text2sql-grpo: never "TRL contributor"; the +1.8 points always says "single run"; no leaderboard
  comparisons.
- mind-ltr: NDCG@10 0.745 to 0.802 always says "controlled synthetic experiment". Retrieval, ranking on real
  MIND data and serving are not built (December 2026).
- vLLM: only the status GitHub shows on the day you publish. Both pull requests were open on 2026-12-28.

**Tilde/strikethrough trap:** literal `~` (meaning "approximately") must be escaped as `\~` in markdown content.
Two unescaped `~` in one paragraph get paired by Prettier ≥3.9 into `~~...~~` (GFM strikethrough).

---

## Social Links (`_data/socials.yml`)

```yaml
cv_pdf: /assets/pdf/Masoud_Rezvani_ML_Engineer_CV.pdf
# no email key: a mailto link gets collected by spam bots; the CV page spells the address out
linkedin_username: smasoudrezvani
scholar_userid: V1flNroAAAAJ
github_username: smasoudrezvani
```

Supported keys come from jekyll-socials plugin. To add a platform not in the plugin,
use `custom_social: { logo: <url>, title: <name>, url: <link> }`.

---

## CV Page

A short experience page. `_pages/cv.md` reads `assets/json/resume.json` (JSONResume) and lists the download
buttons in `cv_downloads`, which `_layouts/cv.liquid` renders.

- Work: Talk360, "ML/AI Engineer", 2026-04 to 2026-11: the retrieval system (keep "during my internship") and
  the LangGraph support agents with memory. Snapp!, "Data Scientist / ML Engineer", 2020-09 to 2025-11, three
  bullets only: the projects listed in brackets, CI/CD (deployment was manual, so never "automated"), and
  mentoring one junior.
- Education: UvA MSc, Tehran MBA, Amirkabir BSc. No certificates, skills or projects on this page.

The two PDFs in `assets/pdf/` are made by hand from the general CVs and are not regenerated on deploy. Remove
the phone number first: the repository is public.

---

## Blog Post Frontmatter Template

```yaml
---
layout: post
title: "Part N: <Title>"
date: YYYY-MM-DD
tags: tag1 tag2
categories: <series-id> # matches series id for category archive
series: <series-id> # used by series hub pages to filter posts
mermaid:
  enabled: true
  zoomable: true
---
```

Supported rich content in posts:

- **LaTeX math** — inline `$...$`, block `$$...$$`
- **Mermaid diagrams** — fenced ```mermaid blocks (enable in frontmatter)
- **ECharts** — interactive charts via ```echarts blocks
- **Block tips** — `{: .block-tip}`, `{: .block-warning}`, `{: .block-danger}`
- **Tables** — write standard markdown tables. Bootstrap classes (`.table .table-bordered .table-striped`) are applied automatically by a JavaScript snippet in `_layouts/post.liquid`. **Do NOT add `{: .table ...}` IAL** — Prettier always inserts a blank line before it, which breaks kramdown and makes borders invisible.

Posts created with the help of NotebookLM should include two block-tip callouts after the intro:

```markdown
> ##### Source
>
> Notes drawn from Chapter N of _Book Title_ by Author.
> {: .block-tip }

> ##### Created With
>
> These notes were structured with the help of [NotebookLM](https://notebooklm.google.com), using podcast-style audio overviews generated from the book chapters.
> {: .block-tip }
```

---

## Series Architecture

Hub page at `/notes/` (`_pages/notes.md`) lists all series from `_data/series.yml`.

Each series has a dedicated page at `/notes/<series-id>/` that filters posts with:

```liquid
{% assign series_posts = site.posts | where: 'series', '<id>' | sort: 'path' | sort: 'date' %}
```

**Why two sorts?** `sort: 'date'` alone breaks when multiple posts share the same date (e.g. all parts published on the same day). Liquid's sort is stable, so sorting by `path` (filename) first, then by `date`, ensures equal-date posts stay in filename/alphabetical order — which is the intended Part 1 → Part 2 → … order. **Never use `sort: 'date'` alone on a series page.**

**The two-digit part-number trap:** When two posts share the same date AND their part numbers cross a power of ten (e.g. "Part 9" and "Part 10"), alphabetical path sort puts "Part 10" before "Part 9" because `'1' < '9'`. The date sort then preserves that wrong order. **Fix: give the higher-numbered post a strictly later date** (e.g. Part 9 → `2026-06-15`, Part 10 → `2026-06-16`). This ensures the date sort correctly separates them regardless of alphabetical path order. This issue recurs every time a series crosses from single-digit to double-digit (Part 9 → 10) or double-digit decades (Part 19 → 20).

### Current Series

| id                       | Title                                 | Source                          | Page                                      |
| ------------------------ | ------------------------------------- | ------------------------------- | ----------------------------------------- |
| `reinforcement-learning` | Reinforcement Learning                | Sutton & Barto (2018)           | `_pages/series-reinforcement-learning.md` |
| `ml-papers`              | ML Papers                             | Standalone deep-dives           | `_pages/series-ml-papers.md`              |
| `game-theory`            | Game Theory                           | Osborne (2003)                  | `_pages/series-game-theory.md`            |
| `ddia`                   | Designing Data-Intensive Applications | Kleppmann & Riccomini (2nd ed.) | `_pages/series-ddia.md`                   |

### Adding a New Series

1. Add entry to `_data/series.yml` (id, title, subtitle, description, icon, url)
2. Create `_pages/series-<id>.md` with permalink `/notes/<id>/`, `nav: false`
   - Use `sort: 'path' | sort: 'date'` — never `sort: 'date'` alone (see note above)
3. New posts: add `series: <id>` and `categories: <id>` to frontmatter

---

## Existing Posts

### Reinforcement Learning series (`series: reinforcement-learning`)

- `2026-04-01-RL intro.md` — Part 1: Comprehensive Intro to RL
- `2026-04-02-Armed Bandit.md` — Part 2: Multi-Armed Bandit
- `2026-04-03-Tabular methods.md` — Part 3: Tabular Methods
- `2026-04-06-RL stability tests.md`
- `2026-04-06-Sarsa vs. qlearning.md`
- `2026-04-07-Function approximation.md`
- `2026-04-08-Policy Gradient.md`
- `2026-04-08-PPO, GRPO, and DPO.md`

### Game Theory series (`series: game-theory`) — based on Osborne (2003)

- `2026-04-20-Game theory intro.md` — overview of all topics
- `2026-04-21-Nash Equilibrium.md`
- `2026-04-21-Mixed Strategies.md`
- `2026-04-21-Extensive Games.md`
- `2026-04-21-Bayesian Games.md`
- `2026-04-21-Bargaining and Coalitions.md`

### ML Papers series (`series: ml-papers`)

- `2026-03-30-muon optimizer.md`
- `2026-03-31-Causal Inference and Impact Evaluation.md`

### Designing Data-Intensive Applications series (`series: ddia`) — based on Kleppmann & Riccomini (2nd ed.)

Notes created with the help of NotebookLM from podcast-style audio overviews of the book chapters.

- `2026-06-04-DDIA Part 1 - Trade-Offs in Data Systems Architecture.md`
- `2026-06-04-DDIA Part 2 - Defining Nonfunctional Requirements.md`
- `2026-06-04-DDIA Part 3 - Data Models and Query Languages.md`
- `2026-06-04-DDIA Part 4 - Storage and Retrieval.md`
- `2026-06-04-DDIA Part 5 - Encoding and Evolution.md`
- `2026-06-06-DDIA Part 6 - Replication.md`
- `2026-06-06-DDIA Part 7 - Sharding.md`
- `2026-06-06-DDIA Part 8 - Transactions.md`
- `2026-06-15-DDIA Part 9 - The Trouble with Distributed Systems.md`
- `2026-06-15-DDIA Part 10 - Consistency and Consensus.md` (frontmatter date: 2026-06-16 — bumped to sort after Part 9)
- `2026-06-26-DDIA Part 11 - Batch Processing.md`
- `2026-06-26-DDIA Part 12 - Stream Processing.md`
- `2026-06-26-DDIA Part 13 - A Philosophy of Streaming Systems.md`
- `2026-06-26-DDIA Part 14 - Doing the Right Thing.md`

---

## Existing Projects (`_projects/`)

| File               | Title                             | importance |
| ------------------ | --------------------------------- | ---------- |
| `text2sql-grpo.md` | RL fine-tuning for text-to-SQL    | 1          |
| `muon.md`          | The Muon optimizer                | 2          |
| `mind-ltr.md`      | Learning-to-rank news recommender | 3          |
| `ticket-triage.md` | LLM support-ticket triage         | 4          |

Each page has the same parts: The question, What I did, Result, What did not work, Links.

**Important:** project `img:` fields must point to files that exist in `assets/img/`, or the broken-link check
fails. None of the four pages has an image.

---

## Pre-Commit Checklist

1. **Check formatting** (mandatory): `uv run --no-project python _design_lab/tools/check_format.py --fix`
   (newest Prettier on a copy with Linux line endings, which is what GitHub does)
2. Build locally: `_design_lab/tools/build_preview.py` (PLAYBOOK section 2)
3. `_design_lab/tools/check_site.py` — every page and header, desktop and phone, dark and light
4. Never commit: data files, model weights, `.env`

### Prettier line-ending side-effect (Windows)

Running `npx prettier . --write` on Windows normalises line endings from LF to CRLF across all touched files. This causes VS Code to show many existing posts as modified (orange **M**) even though **no actual content changed**. `git diff` will show only `LF will be replaced by CRLF` warnings with no content diff lines. This is expected — **do commit these files** (git normalises back to LF in the object store; Linux CI sees clean files). The CI Prettier check passes because it runs on Linux which produces LF. To see only real content changes, use `git diff --ignore-cr-at-eol`.

### Prettier version drift vs CI (recurring failure mode)

The CI workflow (`.github/workflows/prettier.yml`) installs the **latest** `prettier` + `@shopify/prettier-plugin-liquid` fresh on every run — it does NOT use the versions pinned in `package.json`. So whenever a new Prettier release changes formatting rules, CI starts failing even though the local check passes. This caused failures in June–July 2026 (fixed 2026-07-22 by bumping local to prettier 3.9.6 / plugin 1.11.0 and reformatting `_layouts/bib.liquid`).

**If the "Prettier code formatter" CI check fails but local `--check` passes:**

1. `npm install --save-dev --save-exact prettier@latest @shopify/prettier-plugin-liquid@latest`
2. `npx prettier . --write`, then review `git diff --ignore-cr-at-eol` — watch for semantic damage (e.g. the `~` → `~~` strikethrough pairing described in the About Page section).
3. Commit the version bump together with the reformats.

**To reproduce CI exactly on Windows** (CI checks out LF; local working copy is CRLF): create an LF worktree and check there:

```bash
git -c core.autocrlf=false worktree add /tmp/ci-check HEAD --detach
# junction node_modules into it, then: npx prettier . --check
git worktree remove --force /tmp/ci-check   # when done
```

Note: history shows `main` frequently gets bot commits ("Update Google Scholar citations", "Auto update markdown TOC") between local commits — expect `git push` to be rejected and use `git pull --rebase origin main` before pushing.

---

## Local Dev Environment (VS Code & Python)

- `.vscode/settings.json` (committed) exists to keep `bin/update_scholar_citations.py` free of false-positive errors in VS Code. It (a) silences Pylance `reportMissingImports`/`reportMissingModuleSource` and (b) passes `--ignore-missing-imports` to the mypy extension. Multiple checkers run in this workspace (Pylance, mypy, plus one that queries the interpreter directly), so **red files in the Explorer = error diagnostics, not git status** (git-ignored files are gray).
- The script's real deps (`pyyaml`, `types-PyYAML`, `scholarly`) are installed into the local Python 3.13 interpreter (`AppData/Local/Programs/Python/Python313`) via `uv pip install --python <path>` — they are otherwise CI-only (`requirements.txt`).
- `bin/update_scholar_citations.py` has an explicit `citation_data: dict[str, dict]` annotation (line ~64); without it mypy infers an over-narrow type and errors on the nested assignment. Keep the annotation if the file is ever synced from upstream al-folio.

---

## Automated Steps When Using This Skill

> **IMPORTANT:** After creating or editing ANY post, page, or data file using this skill,
> you MUST run `uv run --no-project python _design_lab/tools/check_format.py --fix` before finishing. This is not optional —
> the site's CI pipeline enforces Prettier formatting and will reject non-conforming files.
> Run it unconditionally; it is safe to run on unchanged files (they will be reported as `unchanged`).

---

## Common Tasks (Quick Reference)

**Publish a new post:**

1. Create `_posts/YYYY-MM-DD-Title.md` with correct frontmatter (series + categories fields).
2. Run the formatting check.

**Add a nav page:**

1. Add `nav: true` + `nav_order: N` + capitalized `title:` to the page's frontmatter.
2. Run the formatting check.

**Add or update a paper (Paper Trail):** the `/paper` skill (`.claude/skills/paper/`) has the full route.

1. Append to `_data/papers.yml` with the next `no` (file order is table order):

   ```yaml
   - "no": 69
     category: RL
     title: "Paper title"
     authors: Surname et al.
     journal: arXiv
     year: 2026
     link: https://arxiv.org/abs/...
     why: "One or two sentences in Masoud's own words"
     summary: ""
     status: done
   ```

2. The header needs no prompt, video or code change: it is drawn from this file at build time.
   - Its own sheet and timeline mark: `status` is `done` or `in-progress` **and** `why` is filled.
   - `to-read` only raises that counter. `done` without `why` counts as read but has no sheet.
   - Without `year` the paper goes under "n.d."; many there make the marks too thin to click.
   - Most `to-read` entries have no `why` and no `year` yet: fill both when one is finished.
3. Ask Masoud for the `why` sentence. Never write it for Masoud: the page says "notes in my own words".
4. Run the formatting check, then the usual round (branch, preview, ask, merge).

**Add a new project:**

1. Create `_projects/N_slug.md` with `importance: N` and `category: work`.
2. Only set `img:` if the image file actually exists in `assets/img/` — omit otherwise.
3. Run the formatting check.

**Update the CV:**

1. Edit `assets/json/resume.json` (JSONResume format).
2. Replace the PDFs in `assets/pdf/` by hand if a CV changed (no phone number).
3. Run the formatting check.

**Change social links:**
Edit `_data/socials.yml` — changes take effect after rebuild. Run the formatting check.

**Add a new series:**
Edit `_data/series.yml` + create `_pages/series-<id>.md`. Run the formatting check.
