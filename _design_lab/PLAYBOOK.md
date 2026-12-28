# Playbook: changing the look of the site

Run every command from the repository root. Work on a branch, never directly on `main`.

```bash
git switch main && git pull --rebase && git switch -c design/short-name
```

## 0. What is where

| What | Where |
| --- | --- |
| Which header each page has | `hero:` in the page's front matter (`_pages/`, `_posts/`) |
| Switch for all headers, home video, name, intro, topics, captions | `_data/hero.yml` |
| Header markup | `_includes/hero/` (`head.liquid` video header, `scene.liquid` drawn headers, `data.liquid` map data) |
| Header scripts (no libraries) | `assets/js/hero/` |
| Header styles | `_sass/_hero.scss` |
| Video files | `assets/video/<name>/` |
| Colours | `_sass/_themes.scss` |
| Font | `_sass/_layout.scss` and `third_party_libraries.google_fonts` in `_config.yml` |
| Dark by default | `assets/js/theme.js` |
| Mock-ups, renderers, prompts, tools | `_design_lab/` (not published: Jekyll skips folders starting with `_`) |

## 1. Simple design or animated design

**Turn every animation off** (plain pages; the new colours, font and dark mode stay): in `_data/hero.yml`

```yaml
enabled: false
```

Set it back to `true` whenever you want the headers again. Nothing else changes.

**One page only:** delete or change the `hero:` line in that page's front matter.

| `hero:` | Looks like |
| --- | --- |
| `video` | Full-screen loop with name, buttons and drifting topics (home) |
| `map` | Draggable work map (not used now) |
| `constellation` | Rotating map of everything (not used now) |
| `blog` | A book whose pages release each series' terms (Blog) |
| `projects` | One working panel per project (Projects) |
| `name-map` | Dots spelling the name that turn into a map (not used yet) |
| `terrain` | 3-D loss surface (Publications) |
| `flow` | Flow field with two optimisers (ML Papers) |
| `race` | Optimiser race; on a post it sits under the title (Muon post) |
| `rl`, `game`, `ddia` | Value iteration, replicator dynamics, replication |
| `reading` | Read papers come off a year timeline with the note highlighted (Paper Trail) |

**Text and topics** on the headers: edit `_data/hero.yml`.

**The exact look from before December 2026** (old colours, font, light by default):
`git revert 7fa4eea`, plus `enabled: false`. The last commit before the redesign is `bdf4abe`.

## 2. See it before publishing

Build once, then open:

```bash
uv run --no-project --with jupyter-core --with nbconvert --with pillow python _design_lab/tools/build_preview.py
```

- **Laptop:** double-click `_design_lab/preview.cmd`.
- **Phone:** connect the phone to the same Wi-Fi, double-click `_design_lab/preview_phone.cmd`, and type one
  of the printed addresses on the phone. If Windows Firewall asks, allow **private networks only**.
  If nothing loads: the network is marked "Public" in Windows, or it blocks devices from seeing each
  other (common on office and guest Wi-Fi). A phone hotspot works too. Close the window when done.

Rebuild after every change. Automated check of every page and header (screenshots included):

```bash
uv run --no-project --with playwright python _design_lab/tools/check_site.py                  # Edge
uv run --no-project --with playwright python _design_lab/tools/check_site.py --engine webkit   # Safari's engine
uv run --no-project --with playwright python _design_lab/tools/check_site.py --engine firefox
```

First time for the last two: `uv run --no-project --with playwright playwright install webkit firefox`.
A single jQuery error on the very first page is the CDN loading slowly: run it again.

## 3. Publish

```bash
uv run --no-project python _design_lab/tools/check_format.py      # same check as GitHub; --fix to repair
git add -A && git commit
git push -u origin HEAD
gh pr create --fill
gh pr checks --watch                                              # wait until all are green
gh pr merge --merge                                               # this publishes
git switch main && git pull --rebase
gh run watch                                                      # "Deploy site", pick it from the list
```

### The same in VS Code (Source Control + the GitHub Pull Requests extension)

1. **New work:** click the branch name (bottom left) → `Create new branch from...` → `main`. Before
   committing, run the formatting check above in the terminal; VS Code does not do it.
2. **Source Control** (`Ctrl+Shift+G`): stage, commit, **Publish Branch** (later pushes: **Sync Changes**).
3. **Create Pull Request** (icon at the top of Source Control, or `Ctrl+Shift+P`). Base `main`.
4. In the pull request tab wait for green checks, then pick **Create Merge Commit** and merge.
5. Watch [Actions](https://github.com/smasoudrezvani/smasoudrezvani.github.io/actions) until "Deploy site"
   and "pages-build-deployment" are green.
6. Click the branch name → `main` → **Sync Changes**.

What runs, and when:

| When | What | If it fails |
| --- | --- | --- |
| Pull request | **Deploy site** (builds, but publishes nothing) | Do not merge |
| Pull request | **Prettier code formatter** | `check_format.py --fix`, commit, push |
| Pull request | **CodeQL** | Read the finding before merging |
| After merge | **Deploy site** publishes to `gh-pages`, then **pages build and deployment** | The old site stays up |
| After that | **Check for broken links on site** | The site is already live: fix in a new pull request |

- `main` has no branch protection, so GitHub lets you merge a red pull request. Waiting for green is up to you.
- Use "Create a merge commit", not squash, so single pieces can be reverted later.
- **Do not** run "Deploy site" by hand on a branch (`workflow_dispatch`): that publishes the branch.
- **Undo:** open the merged pull request, press **Revert**, merge the new pull request.
- A bot commits citation counts to `main` a few times a week, so `git pull --rebase` before pushing `main`.

## 4. A new home page video

**1. Get a clip.** Black background, subject a little right of centre, nothing touching the edges.

| Route | How |
| --- | --- |
| claude.ai renders it | `prompts/04-new-hero-video-template.md` (15 minutes last time) |
| AI video tool | `prompts/01-ai-video-tool-prompt.md`; use `--crossfade 1 --black-point 0.05` below |
| Blender, After Effects | Render on black, any size |
| Re-render a head | `mockups/motion/particle-head-hero - claude.ai/` (live one) or `mockups/motion/head/` |

**2. Make the web files** (four videos and a poster; needs ffmpeg):

```bash
uv run --no-project python _design_lab/tools/encode_hero.py path/to/clip.mp4 --name aurora
```

`--crossfade 1` hides the jump where a clip does not loop. `--black-point 0.05` turns dark grey into
black (the page shows a faint box otherwise; the tool warns you). `--crop` fills 4:3 instead of adding bars.

**3. Switch to it** in `_data/hero.yml`: `video: aurora`, a new `video_label`, and the `topics`
(they drift leftwards out of the subject; `topics: []` shows none).

**4. Preview** (section 2), then publish (section 3). To go back: `video: particle-head`.

The header blends the video into the page (`mix-blend-mode: screen`) and, in the light theme, inverts
it. A video with a coloured or bright background needs that removed in `_sass/_hero.scss`.

Re-rendering the current head (Python, gcc, ffmpeg), from its folder:

```bash
gcc -O3 -march=native -ffast-math -shared -fPIC -o librender.so render.c -lm   # Windows: -static, not -fPIC
uv run --no-project --with numpy --with opencv-python python build_head.py model build/head_mesh.npz
uv run --no-project --with numpy --with opencv-python python particle_head.py stills 0 60 120   # preview
uv run --no-project --with numpy --with opencv-python python particle_head.py render
./encode.sh
```

`run.sh` does the same on Linux. What to change (position, colours, turn, length) is listed in that folder's README.

## 5. A new drawn header for a page

1. Add a branch for its name in `_includes/hero/scene.liquid` and set `scripts`.
2. Draw it in `assets/js/hero/<name>.js`. Copy the shape of a scene in `scenes.js`; `fx.js` handles
   sizing, theme changes, reduced motion and pausing off screen.
3. Take colours from CSS variables (`lab.css("--acc")`), so both themes work.
4. Add a caption in `_data/hero.yml`, then `hero: <name>` to the page.

## 6. Build tools

- **GitHub** needs nothing from you: it installs everything on each build.
- **Here:** Ruby with `bundle install` done, Node, ffmpeg, and `uv`. Docker (`docker compose up`,
  port 8080) also works if installed. A portable Ruby that is not on PATH:
  `build_preview.py --ruby C:\path\to\ruby\bin`.
- `Gemfile.lock` is ignored by git, so GitHub uses the **newest** gems at every build. If a build that
  passed before suddenly fails, look there first.

## Things that have bitten

- `Unavailable version ... for ruby on ubuntu-NN` in "Setup Ruby": GitHub moved `ubuntu-latest` to a newer
  Ubuntu. `deploy.yml` and `broken-links-site.yml` are pinned to `ubuntu-24.04` for this reason (December
  2026). When 24.04 is retired, move the pin and raise `ruby-version` together.
- The CSS minifier breaks near-white colours that have transparency (`#ffffffe0`). Keep them solid.
- GitHub checks formatting with the newest Prettier, not the one in `package.json`.
- A literal `~` in Markdown must be written `\~`, or two of them strike through the text between.
- Without ImageMagick a local build has broken project thumbnails; `build_preview.py` makes the copies.
  The CV PDFs in `assets/pdf/` are plain files: nothing regenerates them.

## Asking Claude Code next time

Start with `/site`, then say what you want, for example:

> Switch the site to the plain design for a while. Branch, preview, and wait for me before pushing.

> Make a new home page video of [subject], following _design_lab/PLAYBOOK.md. Show me stills first.
