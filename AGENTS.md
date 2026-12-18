# Maintaining the David Beaver publications website

This repository is intended to be a durable, personally owned academic publications resource. Its data and public interface should remain maintainable by humans and by different AI tools; the live website should not require an AI service.

## Working with the repository

- Work in a separate branch and open a pull request showing exactly what changed. Do not merge or deploy substantive changes without the site owner's approval, unless a specific routine update has been explicitly delegated.
- The repository and its branches are public. Never commit private manuscripts, credentials, unpublished correspondence, sensitive notes, or unlicensed copies of publications.
- Preserve the existing history and assets; do not overwrite or delete archival material without a documented reason. Prefer portable formats, minimal dependencies, and reproducible builds.
- Keep the authoritative bibliography separate from presentation code. Document its schema, validation commands, and build/deployment process as they are established.
- The existing data is in `publications_links_cleaned.yaml`; treat legacy records as candidates for verification rather than a fully validated bibliography. The current interface is `index.html`. The previous HTML prototypes and editor are historical material.

## Bibliographic and editorial standards

- Verify each record against a reliable source (publisher, DOI metadata, author-provided final citation, or authoritative institutional record). Treat search indexes and automatically inferred citations as leads, not proof.
- Preserve the actual author order, title, year, publication status, venue, volume/issue, pages or article number, and DOI where available. Never invent or silently guess missing fields. Flag disagreements or unresolved uncertainties for review.
- Distinguish authored books, edited collections, journal articles, chapters, conference papers, media appearances, and other kinds of output. Distinguish published and accepted works from preprints and works in progress.
- Check candidate duplicates by identifier and bibliographic context; similar titles or multiple versions do not by themselves establish duplication.
- Prefer stable DOI or publisher landing pages and legitimate open-access copies. Verify that links point to the intended work, not just that they respond. Do not redistribute restricted material.
- Allow multiple research-theme labels where useful. Maintain a documented vocabulary; new top-level themes and major taxonomy or narrative changes require editorial review.
- Check affiliations and biographical claims against current authoritative information before updating.

## Release quality

Before a release, validate the bibliography and build, review new or modified links, test searches and filters, check mobile and keyboard usability, and ensure publication records remain useful when JavaScript is unavailable. Investigate unexpected changes in record counts. Establish stable publication URLs and preserve them when changing the site.

Keep a clear distinction between source data, generated site files, and editorial decisions. Maintain a documented rollback procedure and periodic portable backups.
