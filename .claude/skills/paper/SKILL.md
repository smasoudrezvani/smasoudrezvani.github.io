---
name: paper
description: Add or update one paper on the Paper Trail page (_data/papers.yml). Use when Masoud gives a paper title, link, "why it matters" note or summary, or says "update this paper" or "add this paper". Run it as /paper followed by the text.
argument-hint: "<title or link> [why it matters] [summary]"
---

# Paper Trail: one paper

A short route for a data-only change. `/site` is not needed; the rules in `CLAUDE.md` still apply.

Given: "$ARGUMENTS"

## 1. Find the entry

`Grep` `_data/papers.yml` for a short part of the title or the arXiv number, with a few lines around it. Titles in
the file are often short ("DeepSeek-R1"). Do not read the whole file. No match: append a new entry with the next
`no` (file order is table order). Two matches: ask which.

## 2. Edit

```yaml
- "no": 40
  category: LLM
  title: "Full title from the paper"
  authors: DeepSeek-AI
  journal: ""
  year: 2025
  link: https://arxiv.org/abs/2501.12948
  why: His sentence, word for word
  summary: >-
    Problem: ...<br>
    Idea: ...<br>
    Result: ...<br>
    Weak spot: ...
  status: done
```

- `why` and `summary` are Masoud's words. Never write or polish them. If `why` is missing, ask.
- `summary` is printed as raw HTML on one line, so end each line but the last with `<br>`. Do not change the
  template for this: other entries have stray newlines that would start to show.
- A full summary means he has read it: set `done`, and say so when asking to merge. `in-progress` if he says so.
- Change only what he gave. A missing `year` or `link` you may fill from the paper; mention anything else.
- The header sheet and the counters are drawn from this file. No code, prompt or video change.

## 3. Check the numbers

If `why` or `summary` states figures or comparisons, send a `web-fetch` agent to the paper. Ask for the quote
behind each claim from the **latest and the first** arXiv version: figures can differ (DeepSeek-R1 has 71% on AIME
in v1 and 78% in v2). Keep his wording; report a mismatch once, briefly, and let him decide. Skip this step for a
note with no claims.

## 4. Preview

```bash
git switch -c content/paper-<slug>   # from an updated main
uv run --no-project python _design_lab/tools/check_format.py --fix
uv run --no-project --with jupyter-core --with nbconvert --with pillow python _design_lab/tools/build_preview.py
uv run --no-project --with playwright python .claude/skills/paper/shot.py "<part of the title>"
uv run --no-project --with playwright python _design_lab/tools/check_site.py
```

The build takes about three minutes; run it and the site check in the background. Read the four screenshots: the
title fits the sheet, the summary lines break, nothing sticks out on the phone.

## 5. Ask, then publish

Tell him what changed, what you set that he did not give, and any figure that did not match. Ask before commit,
push and merge. After his OK: pull request, wait for green checks, `gh pr merge --merge`, wait for the deploy,
then look at the row on https://smasoudrezvani.github.io/reading-list/ (details in `/site`, "Publishing").
