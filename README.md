# kwabenafrimpong.com

Website of Kwabena Frimpong (Onyameadamfo). Sections: God, Love, Work, Economics, About.

**Rule:** no article is published unless Onyameadamfo has reviewed it and ordered its publication. Nothing is to be taken from his materials and published on anyone's own initiative.

## How it works

- `src/content/` holds articles as Markdown files. Each starts with front matter:

  ```
  ---
  title: Article title
  subtitle: Optional line under the title
  slug: article-title
  section: god | love | work | economics
  date: 2026-12-13
  summary: One or two sentences for lists and sharing.
  status: draft
  ---
  ```

- Only files with `status: published` are built. Everything else is ignored.
- Run `python src/build.py` to regenerate the site, then commit and push to `main`.
- Hostinger deploys `main` to `public_html` automatically within a minute or two.
- `.htaccess` blocks public access to `src/`, Markdown files and Python files.
