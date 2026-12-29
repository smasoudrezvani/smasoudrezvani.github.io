# Leads for the audit

Checked on 29 December 2026 at commit `7bb1f50`. They are leads: verify each one before you list it for removal.
Files dated 27 March 2026 came in with the theme. Files added later may be Masoud's own.

At that commit the built site was about 85 MB in 400 files.

## A. Served on the live website, apparently unwanted

The addresses in the first three points answered on the live site.

- `assets/rendercv/rendercv_output/Albert_Einstein_CV.pdf`: the theme's sample CV, under Masoud's own domain.
  Suggest it first. It belongs with the RenderCV feature in C.
- `ANALYTICS.md`, `SEO.md`, `TROUBLESHOOTING.md` and `requirements.txt` in the root are copied into the site.
  Either exclude them in `_config.yml` or delete them.
- Large or sample files with no reference found: `assets/video/tutorial_al_folio.mp4` (25 MB),
  `assets/img/prof_pic_color.png` (14 MB), `assets/audio/epicaly-short-113909.mp3`, `assets/img/1.jpg` to
  `12.jpg`.
- `assets/plotly/demo.html` (4 MB): the one post that mentions it does so inside an HTML comment.
- `assets/html/relativity.html`, `assets/jupyter/blog.ipynb.html`: sample content. `_layouts/bib.liquid` and
  `distill.liquid` use those folders, so check entry by entry.

## B. Other files with no reference found

- `assets/img/favicon.png` (2 MB; the icon is an emoji), `rhino.png`, `template_error.png`, sample GIFs, the book
  cover, the pexels video: about 6 MB.
- `assets/img/*_preview.png` were added after the theme import and may belong to Masoud's older projects. Ask.

## C. Switched-off features (remove code and data together)

- RenderCV: the CV page uses `resume.json` (`cv_format: jsonresume`). `_data/cv.yml`, `assets/rendercv/`,
  `render-cv.yml`. Check `_layouts/cv.liquid` and the search script first.
- tikzjax, about 9 MB (`assets/js/tikzjax.min.js`, `assets/css/tikzjax.min.css`): no post or page sets
  `tikzjax: true`. Included from `_includes/head.liquid`, `scripts.liquid` and `distill_scripts.liquid`.
- Distill layout, 2.5 MB (`assets/js/distillpub`): no page uses `layout: distill`.
- Includes `audio`, `calendar`, `course_schedule`, `courses`, `projects_horizontal`, `repository/*`; layouts
  `book-review`, `book-shelf`; `_data/repositories.yml`.
- Search is off (`search_enabled: false`) but `search-data.js` is still built.
- Leave the `third_party_libraries` entries unless the whole feature goes.

## D. Theme maintenance files (not on the site)

- Workflows `deploy-image`, `deploy-docker-tag`, `docker-slim` (they publish the theme's Docker images) and
  `lighthouse-badger` (audits the theme's demo site).
- `lighthouse_results/`, `readme_preview/` (4 MB).
- Guides such as `CUSTOMIZE.md`, `FAQ.md`, `INSTALL.md`. `AGENTS.md` and `.github/agents/` link to them: fix that
  in the same commit. Docker files too, if Masoud won't use Docker.

## E. `_design_lab/` (59 MB, mostly videos under `mockups/`)

Not on the site. Ask. `tools/` holds the build and check tools and stays.

## F. Sass and Liquid restructuring

Propose it only for a real maintenance problem.
