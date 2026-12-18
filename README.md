# David Beaver — academic website

The portable source of the personal academic website is this Git repository. The public GitHub Pages site is intended to serve the `master` branch from its root; the ChatGPT Site is a separate preview.

## Update workflow

- Edit `publications_links_cleaned.yaml` for publications and their specific topic tags. A record can carry several tags; the broader topic groups are defined in `build_site.py` and inferred for the filters, not duplicated in the data.
- Edit `build_site.py` for the About, News, CV and books pages and general layout.
- Regenerate and check the site using the commands below. Publication records and the downloadable CV share a single source.
- Review on a branch; merge reviewed changes into `master` for publishing. GitHub Pages must be configured for `master`, root folder. Keep the preview in sync separately.

```sh
python -m pip install PyYAML lxml reportlab
python build_site.py publications_links_cleaned.yaml dist/index.html
python build_cv.py publications_links_cleaned.yaml dist/cv.html
python publish_static.py
```

The generated `dist/` directory is the portable site. The final command mirrors the generated HTML, PDF, images and search-engine discovery files to the repository root for GitHub Pages. Do not edit the generated files directly. The `PUBLIC_SITE_URL` environment variable sets the canonical URL and sitemap origin; regenerate after a domain change.

## Search visibility

After launching at the canonical public URL, verify the site in Google Search Console, submit `sitemap.xml`, and request initial indexing of the home, publications and About pages. Link the new site from the author's university, Google Scholar and ORCID profiles when possible. The site uses ordinary links and static HTML so the publication list is readable without scripts; JavaScript is only needed for filtering.
