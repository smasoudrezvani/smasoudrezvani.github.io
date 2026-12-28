# smasoudrezvani.github.io

Personal website of Masoud Rezvani, built with the [al-folio](https://github.com/alshedivat/al-folio) Jekyll theme.
Live at https://smasoudrezvani.github.io.

## Where the content lives

| To change                                  | Edit                                                                   |
| ------------------------------------------ | ---------------------------------------------------------------------- |
| Home page text, selected work, news switch | `_pages/about.md`                                                      |
| Animated header: intro, status, topics     | `_data/hero.yml`                                                       |
| One-line description and search keywords   | `_config.yml` (`description`, `keywords`)                              |
| Project pages (one file per project)       | `_projects/*.md`                                                       |
| Papers, preprints, thesis                  | `_bibliography/papers.bib`                                             |
| CV page (experience and education)         | `assets/json/resume.json`                                              |
| CV downloads                               | `assets/pdf/`, button labels in `_pages/cv.md`                         |
| Email, LinkedIn, GitHub, Scholar links     | `_data/socials.yml`                                                    |
| News items                                 | `_news/*.md`                                                           |
| Notes (blog posts)                         | `_posts/YYYY-MM-DD-Title.md`                                           |
| Reading list                               | `_data/papers.yml` (`status: to-read / in-progress / done`, `summary`) |
| Look and animations                        | `_design_lab/PLAYBOOK.md`                                              |

## How to update

1. Make a branch: `git switch main && git pull --rebase && git switch -c content/<short-name>`.
2. Edit the file from the table above. Keep every claim true and checkable; no em dashes.
3. Preview: build, then open `_design_lab/preview.cmd`.

   ```bash
   uv run --no-project --with jupyter-core --with nbconvert --with pillow python _design_lab/tools/build_preview.py
   ```

4. Check formatting: `uv run --no-project python _design_lab/tools/check_format.py`.
5. Open a pull request, wait for all checks to be green, then merge to `main`. Merging publishes the site.

The CV PDFs are ordinary files: replace them when a CV changes. No phone number, this repository is public.

In Claude Code, run `/site` for the full context.
