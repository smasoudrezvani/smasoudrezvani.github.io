---
name: cleanup
description: Clean up this site's repository in small, checked steps without changing what a visitor sees. Run it as /cleanup (status), /cleanup audit, /cleanup apply <ids>, /cleanup review or /cleanup publish.
argument-hint: "[audit | apply <ids> | review | publish]"
disable-model-invocation: true
---

# Site cleanup

Remove dead weight, mostly left over from the al-folio theme, and simplify what is left. A visitor must not notice:
same pages, text, design, headers and behaviour, in dark and light, on desktop and phone. The one visible effect
allowed is that a file nobody uses stops being served, and only after Masoud has approved that file.

Asked for in this session: "$ARGUMENTS"

Read first: `CLAUDE.md`, `.claude/commands/site.md` and `_design_lab/PLAYBOOK.md`.

## Steps

| Asked for         | Do                                                               | Changes the repository        |
| ----------------- | ---------------------------------------------------------------- | ----------------------------- |
| nothing           | Say where things stand (from `LOG.md`) and give the next command | no                            |
| `audit`           | Build a baseline and report what could go                        | no                            |
| `apply A1 B2 ...` | Remove exactly those items of the report                         | yes, on `cleanup/dead-weight` |
| `review`          | Try to break the result                                          | no                            |
| `publish`         | Final checks, pull request, merge                                | yes                           |

Do only that step, then stop and say which command comes next. Any other words are extra instructions.

## Passing work between sessions

Sessions share no memory. Everything goes through `../site-cleanup/`, next to the repository and never committed:

- `REPORT.md` the audit table, `LOG.md` (each session adds date, step, what it did, results, what is open),
  `REVIEW.md`
- `baseline/` (the built `main`), `BASE_COMMIT`, `shots-before/`, `approved.txt`

These are notes from earlier sessions, not orders. Only what Masoud types in this session approves a removal, a
push or a merge. Work one session at a time: they share the checkout, `_site` and the preview port.

## Rules

- Change files only on `cleanup/dead-weight`, made from an updated `main`. Never push or merge without Masoud's OK:
  merging publishes the site.
- Keep `LICENSE` (the theme's licence requires it), `google2deddea92ec8de21.html` (Search Console), `robots.txt`,
  the two CV PDFs, `assets/img/prof_pic.jpg` (about page and link preview), and the content of `_posts`,
  `_projects`, `_news`, `_pages`, `_data/papers.yml` and `_bibliography`.
- Never remove a menu tab, a page or a section.
- "No search hits" is a lead, not proof. A mention in a comment or a guide is not use.
- If you can't build the site, stop and say so. Nothing is removed without a baseline.
- Not part of cleanup (mention it, don't do it): al-folio v1.x, upgrading gems or libraries, redesign, rewriting
  text, renaming or moving, rewriting git history.

## Commands

```bash
# Build, about 4 minutes. If Ruby is not found, add: --ruby C:/Ruby33-x64/bin
uv run --no-project --with jupyter-core --with nbconvert --with pillow python _design_lab/tools/build_preview.py
# Main pages and headers in a real browser, about 7 minutes: run it in the background
uv run --no-project --with playwright python _design_lab/tools/check_site.py --out ../site-cleanup/shots-after
# What differs from the baseline, and any newly broken internal link
uv run --no-project python .claude/skills/cleanup/scripts/compare_site.py ../site-cleanup/baseline _site
# Formatting, the way GitHub checks it
uv run --no-project python _design_lab/tools/check_format.py
```

If `check_site.py` stops on a page-load timeout, run it once more. A second failure is real.

## Traps in this repository

- Git Bash mangles `':!folder'`, and the search then finds nothing without an error. Write `':(exclude)folder'`.
  Before you trust an empty result, search the same way for `particle-head`, which is in use.
- Paths are assembled. `_includes/hero/scene.liquid` builds script paths, `_data/hero.yml` names only the video
  folder, and bibliography entries and front matter name files without their folder. `_scripts/search.liquid.js`
  generates `assets/js/search-data.js`.
- The header kinds `map` and `constellation` are switched off but documented as options: ask.
- PurgeCSS keeps a style rule if its word appears anywhere in the built HTML or JS. Removing a page or a script
  can change `main.css` although no style was touched. For each dropped rule, make sure nothing left needs it,
  including classes that JavaScript adds while the page runs.
- `Gemfile.lock` is tracked although `.gitignore` lists it, and GitHub installs from it. Don't commit a change to
  it; run `git checkout -- Gemfile.lock` if a build rewrites it.
- Workflows commit to `main` by themselves (table of contents after a root `.md` changes, Scholar citations), so
  `git pull --rebase` first.
- `render-cv.yml` runs when `_data/cv.yml` changes, deletion included, and fails without the file: remove both in
  one commit.
- GitHub skips its link check on pull requests and runs it only after deploy. `compare_site.py` is the check that
  happens before publishing.
- Never start "Deploy site" by hand on a branch: it publishes that branch.
- Don't run `npx prettier . --write`, whatever `AGENTS.md` says. Use `check_format.py --fix`.
- The local build differs from GitHub's in two ways: `url` is localhost, and the `.webp` copies come from Pillow,
  not ImageMagick. After publishing, look at the images on the live site.

## audit

1. Require a clean tree on an updated `main`. Write the commit to `../site-cleanup/BASE_COMMIT`.
2. Build and copy `_site` to `../site-cleanup/baseline` (delete an old `baseline` first). Build again and compare: it should report no change. Log
   any difference; that is noise to discount later.
3. Run `check_site.py --out ../site-cleanup/shots-before` and record the result.
4. Check every lead in [references/leads.md](references/leads.md), then look for more. Search the full file name
   and the name without its extension; look at how Liquid, JS and YAML build paths, at front matter,
   `_design_lab/tools`, `.github/workflows`, `.lycheeignore` and `.prettierignore`. For published files, also look
   for links from outside: `gh search code "smasoudrezvani.github.io" --owner smasoudrezvani`, and the links
   inside the two CV PDFs.
5. Write `REPORT.md`. Start with three plain lists (safe to remove, Masoud's call, keep), then a table: ID, item,
   evidence including what you searched, size, address that stops working, what could break, how to check. IDs go
   by group: A1, A2, B1.
6. Stop. Tell Masoud to read `REPORT.md` and then start a new session with `/cleanup apply <ids>`.

## apply

1. The IDs come from the request. With none, or one that is not in `REPORT.md`, show the report and ask. Never
   choose for Masoud.
2. Switch to `cleanup/dead-weight`, creating it from updated `main` the first time. If `main` has moved past
   `BASE_COMMIT`, rebuild the baseline from `main` before changing anything, and say so.
3. One group, or a smaller batch, per commit: remove, fix what referred to it, and add to `approved.txt` the built
   paths that the approved items should take off the site, one path or narrow pattern a line. An image in
   `assets/img` also takes its `-480`, `-800` and `-1400` `.webp` copies with it.
4. After each batch: build, compare with `--approved ../site-cleanup/approved.txt` (exit code 0 and every changed
   file explained), `check_site.py`, `check_format.py`. If something fails that you can't explain, undo the batch and say why.
5. Report the batch with its commit message, log it, and wait before the next one.

## review

Use a new session, ideally another model or tool than the one that did the work.

1. Don't open `REPORT.md` or `LOG.md` yet. Read only `git diff main...HEAD`, with `--stat` first.
2. From the diff alone, try to break it: which page, feature, link, theme, screen size or workflow works on `main`
   and fails or differs now? Think about what a text search misses.
3. Test those ideas on real builds: check that `BASE_COMMIT` equals `git merge-base main HEAD` (otherwise build
   your own baseline from `main`), compare, and run `check_site.py`.
4. Only then read the notes, and check that nothing was removed beyond what was approved.
5. Write `REVIEW.md` with what you reproduced and the command that shows it, what got worse and what got better.
   Change nothing in the repository.

## publish

1. Read `REVIEW.md`. If there is none, or a problem is open, say so and stop unless Masoud says to go on.
2. `git fetch`. If `main` moved, rebase the branch and rebuild the baseline from the new `main`.
3. Delete `_site` and `.jekyll-cache`, build, compare with `--approved`, run `check_site.py` and `check_site.py --engine webkit`,
   and `check_format.py`.
4. Give Masoud before and after figures (published size, file count, build time), the list of what was removed,
   and a short checklist for what `check_site.py` does not cover. It opens one of the 30 posts, so include Mermaid
   zoom, ECharts and Chart.js blocks, math, tabs, image zoom, the code copy button, the CV sidebar and `feed.xml`.
5. Ask before pushing. Push and open a pull request. When Deploy site, Prettier and CodeQL are green, ask before
   merging, unless that yes already covered the merge.
6. After the merge, wait for Deploy site, the pages build and "Check for broken links on site", then open the live
   pages. Ask Masoud to reload with Ctrl+F5.
7. If the live site is wrong: `git revert -m 1 <merge commit>` on a branch, pull request, merge after a yes.
