#!/usr/bin/env python3
"""Build a portable static publications site from the canonical YAML bibliography.
Usage: python build_site.py [publications_links_cleaned.yaml] [index.html]
Also writes about.html, news.html and cv.html in the same directory.
Run build_cv.py after this script to regenerate the downloadable CV.
Requires PyYAML (build time only). No JavaScript or network dependency for reading the list.
"""
import html, sys, json, os, re, hashlib
from pathlib import Path
from urllib.parse import urlparse
import yaml

ESC=lambda x:html.escape(str(x),quote=True)
data=yaml.safe_load(Path(sys.argv[1] if len(sys.argv)>1 else 'publications_links_cleaned.yaml').read_text())
assert isinstance(data,list) and all(isinstance(p,dict) and p.get('title') for p in data)
def title(p):return ESC(p['title'])
def kind(p):return str(p.get('type','other'))
def year(p):return str(p.get('year') or '')
def status(p):return 'In press' if str(p.get('status','')).lower()=='in press' else year(p) or 'n.d.'
def authors(p):return ESC(', '.join(p.get('authors') or []))
def url(p):
    u=p.get('link') or ('https://doi.org/'+str(p['doi']) if p.get('doi') else '')
    return u if urlparse(u).scheme in ('https','http') else ''
def link(p, label='Publication link'):
    return '<a class="pub-link" href="'+ESC(url(p))+'">'+ESC(label)+'</a>' if url(p) else ''
def venue(p):
    bits=[]
    if p.get('journal'):
        s='<em>'+ESC(p['journal'])+'</em>'
        if p.get('volume'): s+=' '+ESC(p['volume'])
        if p.get('issue'):s+='('+ESC(p['issue'])+')'
        if p.get('pages'):s+=', '+ESC(p['pages'])
        bits.append(s)
    elif p.get('book'):
        s='In <em>'+ESC(p['book'])+'</em>'
        if p.get('editors'):s+=', ed. '+ESC(', '.join(p['editors']))
        if p.get('publisher'):s+=', '+ESC(p['publisher'])
        if p.get('pages'):s+=', pp. '+ESC(p['pages'])
        bits.append(s)
    elif p.get('source'):
        bits.append('<em>'+ESC(p['source'])+'</em>')
        if p.get('date'):bits.append(ESC(p['date']))
    elif p.get('publisher'):bits.append(ESC(p['publisher']))
    return ', '.join(bits)
labels={'book':'Authored book','edited-volume':'Edited volume','article':'Journal article','conference-paper':'Conference paper','book-chapter':'Book chapter','handbook-chapter':'Handbook chapter','media':'Media','preprint':'Preprint'}
sort=lambda p: (str(p.get('status','')).lower()=='in press', int(p.get('year') or 0) if str(p.get('year') or '').isdigit() else 0)
ordered=sorted(data,key=sort,reverse=True)
def bookcard(p,feature=False):
    covers={
        "The Politics of Language":"book%20cover.jpg",
        "Sense and Sensitivity: How Focus Determines Meaning":"sense-and-sensitivity.webp",
        "Presupposition and Assertion in Dynamic Semantics":"presupposition-and-assertion.webp",
    }
    src=covers.get(p['title'])
    cover=f'<img class="cover" src="{ESC(src)}" alt="Cover of {title(p)}">' if src else '' 
    return f'<article class="book-card {"featured" if feature else ""}">{cover}<div><p class="meta">{ESC(status(p))} · {ESC(p.get("publisher",""))}</p><h3>{title(p)}</h3><p class="byline">{"Edited by " if kind(p)=="edited-volume" else ""}{authors(p)}</p>{link(p,"Publisher page")}</div></article>'
theme_groups={
    "Semantics & Pragmatics": ["Formal Semantics","Pragmatics","Presupposition & Projection","Anaphora & Reference","Definiteness & Uniqueness","Information Structure","Focus & Topic","Questions Under Discussion","Clefts","Prosody","Speech Acts & Assertion","Degree & Intensification","Ambiguity & Vagueness","Time, Events & Modification","Syntax–Semantics Interface"],
    "Language, Society & Politics": ["Social & Political Language","Ideology & Political Discourse","Intergroup Bias & Slurs"],
    "Computation & Cognition": ["Computational & Corpus Linguistics","Language Models","Corpus & Dialogue Analysis","Language & Cognition"],
    "Philosophy & Formal Foundations": ["Philosophy of Language","Logic & Formal Models","Optimality & Optimization"],
    "Research Methods": ["Experimental Methods","Research Methods & Resources"],
}
def filter_themes(tags):
    return tags+["group:"+g for g,ts in theme_groups.items() if set(tags).intersection(ts)]
def pubcard(p,i):
    themes=p.get('themes') or []
    tags=''.join(f'<span>{ESC(t)}</span>' for t in themes)
    return f'<article class="publication" id="publication-{i}" data-type="{ESC(kind(p))}" data-year="{ESC(year(p))}" data-status="{ESC(p.get("status",""))}" data-themes="{ESC("|".join(filter_themes(themes)))}"><div class="date">{ESC(status(p))}</div><div><h3>{title(p)}</h3><p class="byline">{"Edited by " if kind(p)=="edited-volume" else ""}{authors(p)}</p><p class="citation">{venue(p)}</p><div class="details"><span class="type">{ESC(labels.get(kind(p),kind(p)))}</span>{link(p)}</div><div class="themes">{tags}</div></div></article>'
def options(vals):
    return ''.join(f'<option value="{ESC(v)}">{ESC(label)}</option>' for v,label in vals)
types=sorted(set(kind(p) for p in data),key=lambda x:labels.get(x,x))
themes={t for p in data for t in p.get('themes') or []}
assert themes <= {t for ts in theme_groups.values() for t in ts}, themes
def grouped_options():
    return ''.join(f'<optgroup label="{ESC(g)}">'+options([('group:'+g,'All '+g)]+[(t,t) for t in ts if t in themes])+'</optgroup>' for g,ts in theme_groups.items())
years=sorted({year(p) for p in data if year(p)},reverse=True)
booklist=[p for p in ordered if kind(p)=='book']
edited=[p for p in ordered if kind(p)=='edited-volume']
feature=next((p for p in booklist if p.get('featured')),None)
book_html=(bookcard(feature,True) if feature else '')+'<div class="book-grid">'+''.join(bookcard(p) for p in booklist if p is not feature)+'</div>'
edited_html='<div class="book-grid">'+''.join(bookcard(p) for p in edited)+'</div>'
# Render the approved editorial design from separate, editable templates.
from shutil import copy2,copytree
root=Path(__file__).resolve().parent
output=Path(sys.argv[2] if len(sys.argv)>2 else 'index.html')
out=output.parent
out.mkdir(parents=True,exist_ok=True)
templates=root/'site_templates'
base=os.environ.get('PUBLIC_SITE_URL','https://davidbeaver.net/').rstrip('/')+'/'
person={"@context":"https://schema.org","@type":"Person","@id":base+"#david-beaver","name":"David I. Beaver","alternateName":"David Beaver","url":base,"jobTitle":"Professor of Cognitive Science, Linguistics, and Philosophy; Director of CLaMS","affiliation":{"@type":"CollegeOrUniversity","name":"University of Graz"},"sameAs":["https://scholar.google.com/citations?user=hwZU5D4AAAAJ&hl=en","https://orcid.org/0000-0003-1859-4786","https://experts.utexas.edu/david_beaver"]}
pages=[
    ('home','index.html','Home','Academic appointments, biography, and research interests of David Beaver, University of Graz.'),
    ('books','books.html','Books','Books and edited volumes by David Beaver.'),
    ('publications','publications.html','Publications','Complete searchable bibliography of David I. Beaver: semantics, pragmatics, language and society, cognitive science and computational linguistics.'),
    ('news','news.html','News','News, fellowships and upcoming talks by David Beaver.'),
    ('projects','projects.html','Current projects','Current research projects in semantics, pragmatics and computational linguistics.'),
    ('cv','cv.html','CV','Academic appointments, education, fellowships, research, service and downloadable CV.'),
    ('clams','clams.html','CLaMS','Center for Language, Meaning, and Society at the University of Graz.'),
]
subs={'BOOK_CARDS':book_html,'EDITED_CARDS':edited_html,'TYPE_OPTIONS':options([(x,labels.get(x,x)) for x in types]),'THEME_OPTIONS':grouped_options(),'YEAR_OPTIONS':options([(x,x) for x in years]),'PUBLICATION_COUNT':str(len(data)),'PUBLICATIONS':''.join(pubcard(p,i) for i,p in enumerate(ordered,1))}
header=(templates/'header.html').read_text()
style_version=hashlib.sha256((root/'assets/site.css').read_bytes()).hexdigest()[:12]
for i,(key,name,label,desc) in enumerate(pages):
    markup=(templates/f'{key}.html').read_text()
    for k,v in subs.items():markup=markup.replace('{{'+k+'}}',v)
    # Templates already include external link targets; apply to new bibliography records only.
    markup=re.sub(r'<a\b[^>]*\bhref="https?://[^"]+"[^>]*>',lambda m:m.group() if 'target=' in m.group() else m.group()[:-1]+' target="_blank" rel="noopener noreferrer">',markup)
    nav='<nav aria-label="Site navigation"><div class="shell tabs">'+''.join(f'<a class="tab" href="{n}"'+(' aria-current="page"' if k==key else '')+'>'+ESC(l)+'</a>' for k,n,l,d in pages)+'</div></nav>'
    canonical=base+('' if key=='home' else name)
    seo=f'<meta name="description" content="{ESC(desc)}"><link rel="canonical" href="{ESC(canonical)}"><meta property="og:url" content="{ESC(canonical)}">'
    if key=='home':seo+='<script type="application/ld+json">'+json.dumps(person,ensure_ascii=False).replace('<','\\u003c')+'</script>'
    legacy=''
    if key=='home':legacy='<script>if(location.hash==="#books")location.replace("books.html");else if(location.hash==="#all-publications"||location.hash.startsWith("#publication-"))location.replace("publications.html"+location.hash);</script>'
    if key=='news':legacy='<script>if(location.hash==="#current-work")location.replace("projects.html");</script>'
    cls='js all-view' if key=='publications' else 'js'
    doc=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>David Beaver – {ESC(label)}</title>{seo}<link rel="stylesheet" href="assets/site.css?v={style_version}">{legacy}<script>document.documentElement.classList.add("{cls.replace(" ","\",\"")}");</script></head><body data-design="editorial" data-header="reflection" data-fallback-crop="{i%4}"><script src="assets/masthead.js"></script>{header}{nav}\n{markup}'
    if key=='publications':doc+='<script src="assets/publications.js"></script>'
    doc+='</body></html>\n'
    (output if key=='home' else out/name).write_text(doc)
(out/'about.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>David Beaver – Home</title><link rel="canonical" href="{ESC(base)}"><meta http-equiv="refresh" content="0;url=index.html"></head><body><a href="index.html">David Beaver – Home</a></body></html>\n')
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+ESC(base+('' if n=='index.html' else n))+'</loc></url>\n' for n in [x[1] for x in pages]+['David-Beaver-CV.pdf'])+'</urlset>\n')
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n')
if out.resolve()!=root:
    copytree(root/'assets',out/'assets',dirs_exist_ok=True)
    for name in ['book cover.jpg','sense-and-sensitivity.webp','presupposition-and-assertion.webp']:
        copy2(root/name,out/name)
print(f'Built {len(data)} records, {len(pages)} pages and compatibility redirects.')
