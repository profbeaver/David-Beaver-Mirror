# David Beaver — academic website

The portable source of the personal academic website is this Git repository. This temporary mirror serves the `master` branch at https://profbeaver.github.io/David-Beaver-Mirror/. The primary site is https://davidbeaver.net/; canonical URLs point to that primary site. Do not copy the CNAME file from the primary repository.

## Update workflow

- Edit `publications_links_cleaned.yaml` for publications and their specific topic tags. The broader topic groups are defined in `build_site.py`.
- Edit `site_templates/home.html`, `news.html`, `projects.html`, `clams.html` or `cv.html` in the templates directory for public content. The books and publications templates use placeholders filled from the bibliography.
- Edit `assets/site.css` for styling, `assets/masthead.js` for the four pool crops, and replace source photos in `assets/` as appropriate (preserve attribution and licensing).
- Regenerate and check the site using the commands below. Publication records and the downloadable CV share a single source.
- Review on a branch; merge reviewed changes into `master` for publishing. GitHub Pages is configured for `master`, root folder.

```sh
python -m pip install PyYAML lxml reportlab
python build_site.py publications_links_cleaned.yaml dist/index.html
python build_cv.py publications_links_cleaned.yaml dist/cv.html
python publish_static.py
```

The generated `dist/` directory is the portable site. The final command mirrors the generated HTML, PDF, images, assets and search-engine discovery files to the repository root for GitHub Pages. Do not edit generated files directly. The `PUBLIC_SITE_URL` environment variable sets the canonical URL and sitemap origin. Older About and publication hash links are retained through redirects.

## Search visibility

The site uses ordinary links and independently crawlable static HTML pages. JavaScript is only needed for filter controls, compatibility redirects and masthead rotation. Submit `sitemap.xml` to Google Search Console and link the site from academic profiles.
