#!/usr/bin/env python3
"""Mirror portable static output to repository root for branch-based GitHub Pages."""
from pathlib import Path
from shutil import copy2
root=Path(__file__).resolve().parent
dist=root/'dist'
for name in ['index.html','publications.html','about.html','news.html','cv.html','clams.html','David-Beaver-CV.pdf','book cover.jpg','sense-and-sensitivity.webp','presupposition-and-assertion.webp','graz.webp','konstanz.webp','essen.webp','robots.txt','sitemap.xml']:
    copy2(dist/name,root/name)
(root/'.nojekyll').touch()
