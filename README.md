# Null Metric — website

Standalone static website based on the approved **Event Horizon** design: the actual monochrome paraboloid mark and a dimensional, dark geometric field; a charcoal-first editorial Opinions archive with an optional ivory light theme. No projects, research reports, services, ads, trackers, sales, or client information. No network calls at runtime.

This repository contains only Null Metric's public website. Keep private drafts and unrelated files outside the published repository. The source of the homepage is `static/index.html`. `build.py` produces a standalone deployable `dist/` containing only public HTML and three approved assets. The original source logo is not modified; the SVG viewport crops only empty margin. URLs are relative, so the site works both under a GitHub project preview path and at the apex domain.

## Local preview

Requires Python 3.10+ (3.11 recommended).

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python build.py
python -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8765/ ; click Opinions to see the archive. Rebuild after editing source. `dist/` is generated and ignored by Git.

## Preview examples and editorial themes

To review three clearly labeled local-only lorem ipsum posts:

```sh
source .venv/bin/activate
python build.py --preview
python -m http.server 8766 --bind 127.0.0.1 --directory preview-dist
```

Open http://127.0.0.1:8766/opinions/ and click any example article. Dark is the editorial default; the Dark/Light button stores the visitor's explicit preference in the browser; the homepage remains black. The standard `python build.py` only uses `opinions/` and generates `dist/`; local-only examples in the ignored `demo-opinions/` directory never enter `dist/` or the public repository. Both generated output directories are ignored by Git.

## Publishing an opinion

Draft separately (the ignored `drafts/` directory or an individual private draft outside the repo). Once approved and ready for public publication, create a Markdown file in `opinions/` named `YYYY-MM-DD-short-title.md`, with a first-line title and body:

```md
# The actual title

The first paragraph goes here.
```

That example goes nowhere until an actual post is authorized. The build publishes only dated Markdown files placed explicitly in `opinions/`, sorts newest first, and creates one shareable article URL per file. Raw HTML is escaped. The public source folder contains no sample or fake opinions; local-only demo files are kept separately and never deployed. Keep unpublished thoughts, private vault notes and credentials out of the dedicated website repository entirely.

## GitHub Pages

- Source code and approved Markdown opinions live on `main`.
- GitHub Pages publishes the root of the `gh-pages` branch, containing only generated public HTML, CSS, JavaScript and website assets. The `.nojekyll` file disables Jekyll processing. The `static/CNAME` file preserves the configured custom domain (nullmetric.com) in every production build; preview builds do not include it.
- To prepare an approved update, activate the virtual environment, run tests, and commit the reviewed source files on main. Then run `scripts/prepare-pages.sh` to build the public site and make a **local-only** gh-pages commit. Review the generated output and push only main and gh-pages when publication is intended. No push is performed by the script.
- A custom GitHub Actions workflow is available as `deploy/pages.yml.example` for later activation if explicitly desired. The current branch-based deployment needs no account-wide workflow permission.
- Configure the custom domain in the repository's Pages settings only after confirming ownership and reviewing the web DNS changes. Preserve unrelated records.

Official documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site and https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site.

## Verification — 2026-12-24

Local build and all three tests passed, including empty archive, Markdown article generation, link validity, ordering, HTML escaping, and refusal to overwrite unrelated files. The homepage and Opinions navigation rendered and worked in the internal browser at 1280×720 and 390×844. Both logo and approved perspective background are preserved byte-for-byte. The local build output is the only publishing artifact.

2026-12-24: Added the local-only three-post preview (--preview), an article/archive Dark/Light toggle, and dark as the default. Preview fixtures are not part of the public build.
