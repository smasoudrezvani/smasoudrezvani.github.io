@AGENTS.md

# This site (Masoud's notes; the file above is the al-folio theme's)

- Run `/site` for the full context. For anything about looks, read `_design_lab/PLAYBOOK.md`.
- Nothing is pushed or merged without Masoud's OK: merging to `main` publishes the site.
- All animated headers are switched by `enabled:` in `_data/hero.yml`.
- `_design_lab/` is public on GitHub although it is not on the website. Keep private material and other
  designers' files out of it.
- Before committing: `uv run --no-project python _design_lab/tools/check_format.py`.
- Preview: `_design_lab/tools/build_preview.py`, then `_design_lab/preview.cmd` or `preview_phone.cmd`.
- Every page has its own header animation with words from that page; see "Headers, one per page" in `/site`.
  Adding a series or a project means updating its header too.
- For an update round follow "A round of updates" in `/site`: branch, preview, look at screenshots, ask, merge,
  then check the live site.
