#!/usr/bin/env python3
"""Build a portable static publications site from the canonical YAML bibliography.
Usage: python build_site.py [publications_links_cleaned.yaml] [index.html]
Also writes about.html, news.html and cv.html in the same directory.
Run build_cv.py after this script to regenerate the downloadable CV.
Requires PyYAML (build time only). No JavaScript or network dependency for reading the list.
"""
import html, sys, json, os, re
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
page="""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Books and research publications of David Beaver. Browse by topic, publication type and year."><title>David Beaver – Publications</title>
<style>
:root{color-scheme:light;--ink:#172e35;--muted:#52636a;--accent:#0f6666;--line:#dce4e4;--paper:#f7f9f8;--white:#fff}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:var(--paper);font:17px/1.6 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}a{color:var(--accent);text-underline-offset:3px}a:hover{text-decoration-thickness:2px}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #e8ad41;outline-offset:3px}.shell{max-width:1120px;padding:0 36px;margin:auto}
header{background:#173942;color:#fff;padding:39px 0 32px}.identity{display:flex;justify-content:space-between;align-items:end;gap:26px}.identity h1{font-family:Georgia,serif;font-size:clamp(2rem,4vw,3.3rem);line-height:1.04;font-weight:normal;margin:0 0 12px}.identity p{font-size:1.03rem;color:#d4e5e7;margin:0;max-width:640px}.scholar-link{color:#fff;font-size:1rem;font-weight:650;white-space:nowrap;display:inline-block;margin-bottom:3px}.identity .scholar-link:hover{color:#d4e5e7}@media(max-width:740px){.identity .scholar-link{margin-top:14px}}nav{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5;box-shadow:0 2px 6px #17394209}.tabs{display:flex;flex-wrap:wrap;gap:12px;padding-top:14px;padding-bottom:14px;align-items:center}.tab{display:inline-block;text-decoration:none;padding:10px 24px;font-weight:720;border:1px solid var(--accent);border-radius:5px}.tab[aria-current="page"]{background:var(--accent);color:white}.tab:hover{box-shadow:0 0 0 2px #0f666629}.tab.count{margin-left:auto}
main{padding-top:38px!important;padding-bottom:64px!important}h2{font:normal clamp(1.7rem,3vw,2.4rem)/1.2 Georgia,serif;margin:0 0 23px}h3{font:normal 1.36rem/1.28 Georgia,serif;margin:0 0 10px}.section-heading{display:flex;align-items:center;justify-content:space-between;gap:24px}.all-cta{font-weight:700}.books-heading{margin-top:38px}.book-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.book-card{background:white;border:1px solid var(--line);border-radius:8px;padding:27px 28px;display:flex;gap:30px;align-items:center;min-height:180px}.book-card.featured{background:#e8f1ef;border-color:#cddfda;padding:28px 36px;margin-bottom:18px;min-height:290px}.featured h3{font-size:clamp(1.75rem,4vw,2.75rem);max-width:590px}.book-card .cover{width:112px;height:auto;box-shadow:0 8px 18px #172e3526;border-radius:2px;flex-shrink:0}.book-card.featured .cover{width:148px}.meta{color:var(--muted);font-weight:650;font-size:.88rem;margin:0 0 10px}.byline{font-size:1rem;margin:0 0 10px;color:#30454b}.pub-link{display:inline-block;font-weight:650;font-size:.95rem;margin-top:8px}.citation{color:var(--muted);margin:0 0 6px}.pub-filters{background:white;padding:22px;border:1px solid var(--line);border-radius:8px;display:grid;grid-template-columns:2fr 1.1fr 1.4fr 1fr;gap:12px;align-items:end}.field{display:flex;flex-direction:column;gap:5px;font-weight:650;font-size:.85rem}.field input,.field select{font:inherit;font-size:1rem;background:#fff;color:var(--ink);padding:10px 11px;border:1px solid #aebdc0;border-radius:4px;width:100%;min-width:0}.filter-status{display:flex;justify-content:space-between;align-items:center;margin:14px 0 10px;color:var(--muted);font-size:.92rem}.reset{font:inherit;background:none;border:0;text-decoration:underline;color:var(--accent);font-weight:650;cursor:pointer}.publication{display:grid;grid-template-columns:82px 1fr;gap:15px;background:white;border-bottom:1px solid var(--line);padding:22px 22px}.publication:first-child{border-radius:7px 7px 0 0}.publication:last-child{border-radius:0 0 7px 7px}.publication h3{font-family:inherit;font-weight:650;font-size:1.08rem;line-height:1.45;margin-bottom:5px}.date{font-weight:700;color:var(--accent);font-size:1rem}.details{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;font-size:.86rem}.type{font-weight:650;color:var(--muted)}.themes{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.themes span{font-size:.78rem;color:#345459;background:#eef3f1;padding:2px 8px;border-radius:4px}.empty{padding:28px;background:white;text-align:center}.no-js-note{color:var(--muted)}[hidden]{display:none!important}.js #all-publications{display:none}.js.all-view #books{display:none}.js.all-view #all-publications{display:block}.js #all-publications:focus{outline:none}.js .no-js-note{display:none}html:not(.js) .pub-filters,html:not(.js) .filter-status{display:none}.book-bottom{text-align:center;margin:32px 0 0}.book-bottom .tab{background:var(--accent);color:white}
@media(max-width:740px){.shell{padding-left:20px;padding-right:20px}.identity{align-items:flex-start;display:block}.book-grid{grid-template-columns:1fr}.book-card.featured{padding:25px;gap:20px}.book-card .cover{width:96px}.book-card.featured .cover{width:110px}.pub-filters{grid-template-columns:1fr 1fr}.field:first-child{grid-column:span 2}.publication{grid-template-columns:1fr;padding:20px}.section-heading{flex-wrap:wrap}main{padding-top:28px!important}.tab{padding:10px 17px}}@media(max-width:370px){.book-card .cover,.book-card.featured .cover{width:82px}.book-card{padding:18px}.book-card.featured{padding:17px;gap:12px}.tabs{gap:7px}.tab{padding:8px 11px}}
.about-layout{max-width:820px}.about-role{background:#e8f1ef;border:1px solid #cddfda;border-radius:8px;padding:27px 32px;margin:0 0 34px}.about-role h3{font-size:clamp(1.45rem,3vw,2rem);line-height:1.25;margin:0 0 10px}.about-role p{margin:8px 0}.about-section{margin:0 0 35px}.about-section h2{margin-bottom:14px}.about-section p{margin:0 0 16px}.about-links{display:flex;flex-wrap:wrap;gap:10px 24px;font-weight:650}@media(max-width:740px){.about-role{padding:22px}}.news-layout{max-width:960px}.news-block{background:#fff;border:1px solid var(--line);border-radius:8px;padding:24px 28px;margin-bottom:16px}.news-block.lead{background:#e8f1ef;border-color:#cddfda}.news-block h3{margin:0 0 10px;font-size:1.5rem}.news-block p{margin:0 0 12px}.news-block p:last-child{margin-bottom:0}.news-block .meta{margin-bottom:7px}.cv-layout{max-width:900px}.cv-section{margin:0 0 30px}.cv-section h2{margin-bottom:14px}.cv-list{margin:0;padding:0;list-style:none;border-top:1px solid var(--line)}.cv-list li{display:grid;grid-template-columns:125px minmax(0,1fr);gap:16px;padding:12px 0;border-bottom:1px solid var(--line)}.cv-date{color:var(--muted);font-weight:650;font-size:.95rem}.cv-list p{margin:0}.cv-intro{margin:0 0 30px}.cv-intro p{margin:5px 0}.cv-bullets{padding-left:22px;margin-top:8px}.cv-bullets li{margin-bottom:8px}@media(max-width:550px){.cv-list li{grid-template-columns:1fr;gap:3px}}@media print{body{background:#fff;font-size:11pt;color:#000}header{background:#fff;color:#000;padding:0 0 12px}.identity p{color:#000}nav,.scholar-link,.print-hide{display:none!important}.shell{max-width:none;padding:0}main{padding-top:10px!important}.cv-list li{break-inside:avoid}.cv-section h2{break-after:avoid}.cv-section{margin-bottom:16px}.cv-section h2{font-size:16pt}.cv-date{color:#333}}.news-heading{margin-top:36px}.city-news{display:grid;grid-template-columns:220px minmax(0,1fr);align-items:start;gap:24px}.city-photo{margin:0}.city-photo img{width:100%;height:auto;display:block;border-radius:4px}.city-photo figcaption{font-size:.77rem;line-height:1.35;color:var(--muted);margin:7px 0 0}.city-photo figcaption a{color:inherit}@media(max-width:650px){.city-news{grid-template-columns:1fr;gap:16px}.city-photo{max-width:320px}}.project-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.project-grid .news-block{margin:0}.project-grid .news-block h3{font-size:1.38rem}.project-grid .news-block p{margin-bottom:12px}.project-grid .news-block p:last-child{margin-bottom:0}@media(max-width:740px){.project-grid{grid-template-columns:1fr}.news-block{padding:20px}}
</style><script>document.documentElement.classList.add('js');if(location.hash==='#all-publications')document.documentElement.classList.add('all-view');</script></head>
<body><header><div class="shell identity"><div><h1>David Beaver</h1><p>Research on meaning, communication, and the social and political role of language.</p></div><a class="scholar-link" href="https://scholar.google.com/citations?user=hwZU5D4AAAAJ&amp;hl=en">Google Scholar</a></div></header>
<nav aria-label="Site navigation"><div class="shell tabs"><a class="tab" id="books-tab" href="#books" aria-current="page">Books</a><a class="tab" id="all-tab" href="#all-publications">All publications</a><a class="tab" id="about-tab" href="about.html">About me</a><a class="tab" id="news-tab" href="news.html">News &amp; current work</a><a class="tab" id="cv-tab" href="cv.html">CV</a><a class="tab" id="clams-tab" href="clams.html">CLaMS</a></div></nav>
<main class="shell"><section id="books"><div class="section-heading"><h2>Authored books</h2><a class="all-cta" href="#all-publications">Browse all publications</a></div>
BOOK_CARDS
<h2 class="books-heading">Edited volumes</h2>
EDITED_CARDS
<div class="book-bottom"><a class="tab" href="#all-publications">Explore all publications</a></div></section>
<section id="all-publications"><div class="section-heading"><h2>All publications</h2></div>
<p class="no-js-note">The complete bibliography is listed below.</p>
<div class="pub-filters" role="search" aria-label="Filter publications"><label class="field">Search<input id="search" type="search" placeholder="Title, author or venue"></label><label class="field">Type<select id="type"><option value="">All types</option>TYPE_OPTIONS</select></label><label class="field">Research area or topic<select id="theme"><option value="">All themes</option>THEME_OPTIONS</select></label><label class="field">Year<select id="year"><option value="">All years</option><option value="in-press">In press</option>YEAR_OPTIONS</select></label></div>
<div class="filter-status"><div id="count" aria-live="polite">PUBLICATION_COUNT publications</div><button class="reset" type="button" id="reset">Clear filters</button></div>
<div id="pubs">PUBLICATIONS</div><p class="empty" id="empty" hidden>No publications match these filters.</p>
</section></main>
<script>
(()=>{const root=document.documentElement, books=document.getElementById('books-tab'), all=document.getElementById('all-tab');
function view(){const show=location.hash==='#all-publications'||location.hash.startsWith('#publication-');root.classList.toggle('all-view',show);books.toggleAttribute('aria-current',!show);all.toggleAttribute('aria-current',show);if(show)all.setAttribute('aria-current','page');else books.setAttribute('aria-current','page');}
window.addEventListener('hashchange',view);view();document.querySelectorAll('a[href="#books"],a[href="#all-publications"]').forEach(a=>a.addEventListener('click',()=>window.scrollTo(0,0)));
const search=document.getElementById('search'),type=document.getElementById('type'),theme=document.getElementById('theme'),year=document.getElementById('year'),count=document.getElementById('count'),empty=document.getElementById('empty'),rows=[...document.querySelectorAll('.publication')];
const clean=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function filter(){let n=0;rows.forEach(r=>{const y=year.value,match=(!type.value||r.dataset.type===type.value)&&(!theme.value||r.dataset.themes.split('|').includes(theme.value))&&(!y||(y==='in-press'?r.dataset.status==='in press':r.dataset.year===y))&&clean(r.textContent).includes(clean(search.value.trim()));r.hidden=!match;if(match)n++;});count.textContent=n+' of '+rows.length+' publications';empty.hidden=n!==0;}
[search,type,theme,year].forEach(el=>el.addEventListener(el===search?'input':'change',filter));document.getElementById('reset').addEventListener('click',()=>{[search,type,theme,year].forEach(el=>el.value='');filter();});filter();})();
</script></body></html>"""
for key,val in {'BOOK_CARDS':book_html,'EDITED_CARDS':edited_html,'TYPE_OPTIONS':options([(x,labels.get(x,x)) for x in types]),'THEME_OPTIONS':grouped_options(),'YEAR_OPTIONS':options([(x,x) for x in years]),'PUBLICATION_COUNT':str(len(data)),'PUBLICATIONS':''.join(pubcard(p,i) for i,p in enumerate(ordered,1))}.items():page=page.replace(key,val)
output=Path(sys.argv[2] if len(sys.argv)>2 else 'index.html')
# The two formerly hash-based tabs now have crawlable, independently indexable URLs.
# Old bookmarks still resolve to the new bibliography.
books_start=page.index('<section id="books">')
pubs_start=page.index('<section id="all-publications">')
home=page[:pubs_start]+'</main></body></html>'
home=home.replace('<main class="shell"><section id="books">', '<main class="shell">'+'''<section class="about-section"><p><strong>Postdoctoral opportunity at CLaMS:</strong> We are hiring in semantics and pragmatics. Apply by 1 February 2027. <a href="https://jobs.uni-graz.at/en/jobs/c34626b0-e05e-4582-b7df-b3c16f88ca01">Job details and application</a>.</p></section>'''+'<section id="books">')
old_start="<script>document.documentElement.classList.add('js');if(location.hash==='#all-publications')document.documentElement.classList.add('all-view');</script>"
home=home.replace(old_start,"<script>if(location.hash==='#all-publications'||location.hash.startsWith('#publication-'))location.replace('publications.html'+location.hash);</script>")
pubpage=page[:books_start]+page[pubs_start:]
pubpage=pubpage.replace(old_start,"<script>document.documentElement.classList.add('js','all-view');</script>")
pubpage=pubpage.replace("const show=location.hash==='#all-publications'||location.hash.startsWith('#publication-');","const show=true;")
pubpage=pubpage.replace('David Beaver – Publications</title>','David Beaver – All publications</title>').replace('Books and research publications of David Beaver. Browse by topic, publication type and year.','Complete searchable bibliography of David I. Beaver: semantics, pragmatics, language and society, cognitive science and computational linguistics.')
def nav_links(markup):
    return markup.replace('href="#books"','href="index.html"').replace('href="#all-publications"','href="publications.html"').replace('href="index.html#all-publications"','href="publications.html"').replace('href="index.html#books"','href="index.html"')
output.write_text(nav_links(home))
output.with_name('publications.html').write_text(nav_links(pubpage))
# Share the publication page's header, navigation and visual system.
about_header=page.split('<main class="shell">',1)[0].replace('David Beaver – Publications</title>','David Beaver – About me</title>').replace('Books and research publications of David Beaver. Browse by topic, publication type and year.','David Beaver: academic appointments, biography, and research interests.').replace('<script>document.documentElement.classList.add('+"'js'"+');if(location.hash==='+"'#all-publications'"+')document.documentElement.classList.add('+"'all-view'"+');</script>','').replace('href="#books" aria-current="page"','href="index.html#books"').replace('href="#all-publications">All publications','href="index.html#all-publications">All publications').replace('href="about.html">About me','href="about.html" aria-current="page">About me')
about_body="""<main class="shell"><div class="about-layout"><h2>About me</h2>
<div class="about-role"><h3>Director of the Center for Language, Meaning and Society (CLaMS)</h3><p><strong>Professor of Cognitive Science, Linguistics, and Philosophy, University of Graz, Austria</strong></p><p>Professor Emeritus, University of Texas at Austin.</p><p class="about-links"><a href="clams.html">CLaMS at the University of Graz</a><a href="https://experts.utexas.edu/david_beaver">UT Austin profile</a></p></div>
<section class="about-section"><h2>Biography</h2>
<p>I am a linguist and philosopher with a background in physics, philosophy, artificial intelligence and cognitive science. I studied physics and philosophy at the University of Bristol, and obtained an MSc in artificial intelligence and a PhD in cognitive science from the University of Edinburgh (1995).</p>
<p>Before joining the University of Texas at Austin in 2007, I spent nine years on the linguistics faculty at Stanford University. At UT Austin I was a professor of linguistics and philosophy and directed the Cognitive Science Program. In 2026, after two decades at UT Austin, I became Professor Emeritus. In 2026 I joined the University of Graz as director of the newly established CLaMS, working with deputy director Ashwini Deo.</p>
<p>I am a founding editor of the journal <em>Semantics and Pragmatics</em>. My books include <em>Presupposition and Assertion in Dynamic Semantics</em> (2001), <em>Sense and Sensitivity</em> (2008, with Brady Clark), and <em>The Politics of Language</em> (2023, with Jason Stanley).</p></section>
<section class="about-section"><h2>Research and teaching</h2>
<p>My research and teaching focus on linguistic meaning, an area traditionally divided into semantics and pragmatics. I combine computational analysis of large text corpora, experimental research, and theoretical modeling drawing on logic and statistics.</p>
<p>Much of my work has concerned <strong>presupposition</strong> (how what we take for granted is reflected in what we say), <strong>anaphora</strong> (how expressions such as pronouns acquire their meaning from context), and <strong>information structure</strong>, including topic and focus (how intonation and other linguistic features indicate which question is being addressed and what the answer is).</p>
<p>I am also interested in the semantics of time and events, computational methods for identifying psychological and social features of texts and dialogues, and broader philosophical, psychological and computational questions in cognitive science.</p>
<p>More recently, I have explored how linguistic meaning is shaped by and helps shape social and political life. In particular, I am interested in how language coordinates people's beliefs, attitudes and actions, how it can divide them, and how its effects can extend beyond what speakers explicitly say. These questions are central to my work at CLaMS.</p></section>
<div class="about-links"><a href="index.html#books">Books</a><a href="index.html#all-publications">All publications</a><a href="news.html">News &amp; current work</a><a href="cv.html#speaker-bio">Short speaker biography and CV</a></div>
</div></main></body></html>"""
output.with_name('about.html').write_text(about_header+about_body)
news_header=about_header.replace('David Beaver – About me</title>','David Beaver – News &amp; current work</title>').replace('David Beaver: academic appointments, biography, and research interests.','David Beaver: recent news, fellowships, and research projects.').replace('href="about.html" aria-current="page"','href="about.html"').replace('href="news.html">News','href="news.html" aria-current="page">News')
news_body="""<main class="shell"><div class="news-layout">
<h2>News</h2>
<article class="news-block lead"><h3>Postdoctoral opportunity at CLaMS</h3><p><strong>We are hiring</strong> a postdoctoral researcher in semantics and pragmatics at CLaMS, University of Graz. The full-time position is for two years, with an anticipated start around mid-March 2027. Applications close <strong>1 February 2027</strong>. <a href="https://jobs.uni-graz.at/en/jobs/c34626b0-e05e-4582-b7df-b3c16f88ca01">Job details and application</a>.</p><p><a href="clams.html">About CLaMS</a></p></article>
<article class="news-block city-news"><figure class="city-photo"><img src="graz.webp" alt="Graz from the Schlossberg" loading="lazy" width="660" height="441"><figcaption><a href="https://commons.wikimedia.org/wiki/File:City_of_Graz,_from_Grazer_Schlo%C3%9Fberg.jpg">Kevinsmithnyc / Wikimedia Commons</a> · <a href="https://creativecommons.org/licenses/by-sa/3.0/at/">CC BY-SA 3.0 AT</a> (resized)</figcaption></figure><div><p class="meta">2026</p><h3>A new chapter in Graz</h3><p>After two decades at the University of Texas at Austin, I have become Professor Emeritus and taken up a new position as Professor of Cognitive Science, Linguistics, and Philosophy at the University of Graz and Director of the Center for Language, Meaning and Society (CLaMS). I am loving my new colleagues and my beautiful new home city!</p><p class="about-links"><a href="clams.html">CLaMS</a><a href="https://www.graztourismus.at/en/sightseeing-culture/discover-graz">Discover Graz</a></p></div></article>
<article class="news-block city-news"><figure class="city-photo"><img src="konstanz.webp" alt="Konstanz harbour and Lake Constance" loading="lazy" width="660" height="440"><figcaption><a href="https://commons.wikimedia.org/wiki/File:Konstanz(er)_Trichter.jpg">JoachimKohler-HB / Wikimedia Commons</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> (resized)</figcaption></figure><div><p class="meta">June–August 2026 · Konstanz, Germany</p><h3>Senior Fellow at the Cluster of Excellence “The Politics of Inequality”, University of Konstanz</h3><p>I enjoyed interacting with linguists and philosophers in Konstanz, and worked with <a href="https://nadinebade.de/">Nadine Bade</a> on an update to the entry on presupposition in the <em>Stanford Encyclopedia of Philosophy</em>.</p><p class="about-links"><a href="https://www.exc.uni-konstanz.de/ungleichheit/news-und-events/events/kalender-details/termin/in-equality-colloquium-david-beaver/">In_equality Colloquium</a><a href="https://plato.stanford.edu/entries/presupposition/">Current SEP article on presupposition</a></p></div></article>
<article class="news-block city-news"><figure class="city-photo"><img src="essen.webp" alt="Aerial view of central Essen" loading="lazy" width="660" height="438"><figcaption><a href="https://commons.wikimedia.org/wiki/File:Aerial_view_of_Essen.jpg">Drdavid41 / Wikimedia Commons</a> · <a href="https://creativecommons.org/licenses/by-sa/4.0/">CC BY-SA 4.0</a> (resized)</figcaption></figure><div><p class="meta">Upcoming fellowship · Essen, Germany</p><h3>University Alliance Ruhr</h3><p>I look forward to collaborating with <a href="https://www.sprachsystem.ruhr-uni-bochum.de/gls/team/danielgutzmann.html.en">Daniel Gutzmann</a> at Ruhr University Bochum on <em>Who Is My Neighbor? Uncovering the Hidden Semantics of Difference and Inequality</em>. The project explores how subtle aspects of meaning shape our sense of group membership, fairness and moral obligation.</p><p><a href="https://www.sprachsystem.ruhr-uni-bochum.de/gls/team/danielgutzmann.html.en">Daniel Gutzmann — University profile</a></p></div></article>
<h2 class="news-heading" id="upcoming-talks">Upcoming talks</h2>
<article class="news-block"><p class="meta">March 2027 · Jena, Germany</p><h3>At-issueness under the microscope</h3><p>Invited talk at the DGfS 2027 workshop, during the annual conference (3–5 March).</p><p><a href="https://www.sprachsystem.ruhr-uni-bochum.de/veranstaltungen/DGfS-2027-Workshop-At-issueness.html.en">Workshop details</a></p></article>
<article class="news-block"><p class="meta">10–11 March 2027 · Düsseldorf, Germany</p><h3>Social Meaning Workshop</h3></article>
<article class="news-block"><p class="meta">3–4 June 2027 · Tübingen, Germany</p><h3>Inference Workshop</h3></article>
<h2 class="news-heading" id="current-work">Current work</h2>
<div class="project-grid">
<article class="news-block"><h3>Speech Acts, Big and Small</h3><p>How do linguistic acts, from the smallest contributions to a conversation to larger social and political interventions, coordinate people’s beliefs, attitudes and practices? I am exploring how speech act theory can account for these effects.</p></article>
<article class="news-block"><h3>The meaning and history of <em>very</em></h3><p>With <a href="https://online.uni-graz.at/kfu_online/pl/ui/%24ctx%3Bdesign%3Dca2%3Bheader%3Dmax%3Blang%3DEN/wbforschungsportal.cbshowportal?pPersonNr=142497">Ashwini Deo</a>. We are studying the semantics and historical development of intensifiers, including how <em>very</em> can mark degree or signal that something is especially noteworthy, combining theoretical work with historical corpus evidence.</p></article>
<article class="news-block"><h3>Static Locus Semantics</h3><p>With <a href="https://homepage.uni-graz.at/en/edgar.onea-gaspar/">Edgar Onea</a>. We are developing a static logical framework that accounts for discourse anaphora, donkey anaphora and cataphora by separating meaning from the bookkeeping of discourse referents.</p></article>
<article class="news-block"><h3>Computational pragmatics and language models</h3><p>With <a href="https://asherz720.github.io/">Anshun (Asher) Zheng</a>, <a href="https://jessyli.com/">Junyi (Jessy) Li</a> and other collaborators. We use computational experiments to explore strategic dialogue, rule induction and the sensitivity of language models to speech acts.</p><p class="about-links"><a href="https://aclanthology.org/2026.dnd-17.1/">Strategic Dialogue Assessment</a><a href="https://arxiv.org/abs/2606.02556">Hero’s Journey</a><a href="https://arxiv.org/abs/2610.25586">Assertion and Belief</a></p></article>
</div></div></main></body></html>"""
output.with_name('news.html').write_text(news_header+news_body)
cv_header=about_header.replace('David Beaver – About me</title>','David Beaver – Curriculum vitae</title>').replace('David Beaver: academic appointments, biography, and research interests.','David Beaver: selected academic appointments, education, fellowships, research and service.').replace('href="about.html" aria-current="page"','href="about.html"').replace('href="cv.html">CV','href="cv.html" aria-current="page">CV')
cv_body="""<main class="shell"><div class="cv-layout">
<h2>Curriculum vitae</h2>
<div class="cv-intro"><p><strong>David I. Beaver</strong></p><p>Director, Center for Language, Meaning and Society (CLaMS)<br>Professor of Cognitive Science, Linguistics, and Philosophy, University of Graz<br>Professor Emeritus, University of Texas at Austin</p><p><a href="mailto:david.beaver@uni-graz.at">david.beaver@uni-graz.at</a></p><p class="about-links print-hide"><a class="tab" style="background:var(--accent);color:white" href="David-Beaver-CV.pdf" download>Download CV (PDF, with publications)</a><a href="index.html#all-publications">Publications</a><a href="https://scholar.google.com/citations?user=hwZU5D4AAAAJ&amp;hl=en">Google Scholar</a></p></div>
<section class="cv-section" id="speaker-bio"><h2>Short biography for introductions</h2><p>David Beaver is Professor of Cognitive Science, Linguistics, and Philosophy at the University of Graz, where he directs the Center for Language, Meaning and Society (CLaMS), and Professor Emeritus at the University of Texas at Austin. He previously taught at Stanford University and directed the Cognitive Science Program at UT Austin. His research combines formal, experimental and computational approaches to linguistic meaning, with particular interests in presupposition, anaphora, information structure, and the role of language in social and political life. He is a founding editor of <em>Semantics and Pragmatics</em>, a Fellow of the Linguistic Society of America, and co-author, with Jason Stanley, of <em>The Politics of Language</em> (Princeton University Press, 2023).</p></section>
<section class="cv-section"><h2>Academic appointments</h2><ul class="cv-list">
<li><span class="cv-date">2026–present</span><p><strong>University of Graz</strong> — Professor of Cognitive Science, Linguistics, and Philosophy; Director of CLaMS.</p></li>
<li><span class="cv-date">2026–present</span><p><strong>University of Texas at Austin</strong> — Professor Emeritus.</p></li>
<li><span class="cv-date">2011–2026</span><p>Professor, Departments of Linguistics and Philosophy, UT Austin.</p></li>
<li><span class="cv-date">2007–2026</span><p>Director, Cognitive Science Program, UT Austin.</p></li>
<li><span class="cv-date">2006–2011</span><p>Associate Professor, UT Austin (visiting in autumn 2006).</p></li>
<li><span class="cv-date">2006</span><p>Visiting Researcher, Palo Alto Research Center (PARC).</p></li>
<li><span class="cv-date">1997–2007</span><p>Assistant Professor (1997–2005), then Associate Professor (2005–2007), Department of Linguistics, Stanford University.</p></li>
<li><span class="cv-date">1992–1997</span><p>Earlier research and visiting appointments at the Universities of Amsterdam, Edinburgh, Nijmegen and KU Brabant.</p></li></ul></section>
<section class="cv-section"><h2>Education</h2><ul class="cv-list">
<li><span class="cv-date">1995</span><p>PhD, Cognitive Science, University of Edinburgh.</p></li>
<li><span class="cv-date">1989</span><p>MSc, Artificial Intelligence, University of Edinburgh.</p></li>
<li><span class="cv-date">1988</span><p>BSc (Joint Hons.), Physics and Philosophy, University of Bristol.</p></li></ul></section>
<section class="cv-section"><h2>Selected honors and fellowships</h2><ul class="cv-list">
<li><span class="cv-date">2027 (upcoming)</span><p>Senior Fellowship, University Alliance Ruhr.</p></li>
<li><span class="cv-date">2026</span><p>Senior Fellow, Cluster of Excellence “The Politics of Inequality”, University of Konstanz (June–August).</p></li>
<li><span class="cv-date">2021</span><p>Fellow of the Linguistic Society of America.</p></li>
<li><span class="cv-date">2014</span><p>LSA Best Paper in <em>Language</em> award for 2013, for “Towards a Taxonomy of Projective Content” (with Judith Tonhauser, Craige Roberts and Mandy Simons).</p></li>
<li><span class="cv-date">2004–2005</span><p>Charles H. Ryskamp Research Fellowship, American Council of Learned Societies.</p></li>
<li><span class="cv-date">2001–2002</span><p>Stanford Humanities Center Fellowship.</p></li></ul></section>
<section class="cv-section"><h2>Research interests</h2><p>Semantics and pragmatics; presupposition, anaphora, focus and information structure; speech acts and discourse; social and political meaning; computational linguistics and cognitive science.</p><p>Approaches include formal modeling, corpus research, experiments, and computational analysis.</p><p class="print-hide"><a href="news.html#current-work">Current research projects</a></p></section>
<section class="cv-section"><h2>Selected books</h2><ul class="cv-list">
<li><span class="cv-date">2023</span><p><em>The Politics of Language</em>, with Jason Stanley. Princeton University Press.</p></li>
<li><span class="cv-date">2008</span><p><em>Sense and Sensitivity: How Focus Determines Meaning</em>, with Brady Clark. Blackwell.</p></li>
<li><span class="cv-date">2001</span><p><em>Presupposition and Assertion in Dynamic Semantics</em>. CSLI Publications.</p></li></ul><p class="print-hide"><a href="index.html#books">All books and edited volumes</a> · <a href="index.html#all-publications">Full website bibliography</a></p></section>
<section class="cv-section"><h2>Selected funded research</h2><ul class="cv-list">
<li><span class="cv-date">2015–2018</span><p>NSF: <em>What’s the Question? A cross-linguistic investigation into compositional and pragmatic constraints on the question under discussion</em> (PI).</p></li>
<li><span class="cv-date">2010–2013</span><p>NSF: <em>Semantics and Pragmatics of Projective Meaning across Languages</em> (PI).</p></li>
<li><span class="cv-date">2009–2013</span><p>NSF: <em>Modeling Discourse and Social Dynamics in Authoritarian Regimes</em> (PI).</p></li>
<li><span class="cv-date">2010–2012</span><p>New York Community Trust: <em>Spatial and Temporal Analysis of Multilingual Texts</em> (co-PI).</p></li></ul></section>
<section class="cv-section"><h2>Selected professional service</h2><ul class="cv-list">
<li><span class="cv-date">2007–2021</span><p>Joint founding editor, <em>Semantics and Pragmatics</em>; joint editor-in-chief 2007–2019 and joint managing editor 2019–2021.</p></li>
<li><span class="cv-date">2014–2023</span><p>Chair, steering committee of the North American Summer School in Logic, Language and Information (NASSLLI); summer school director in 2012.</p></li>
<li><span class="cv-date">2016–2024</span><p>European Research Council scientific panel member (seven panels).</p></li>
<li><span class="cv-date">2024</span><p>Fulbright National Screening Committee member.</p></li>
<li><span class="cv-date">2005–2009</span><p>Associate editor, <em>Journal of Semantics</em>; editorial board service for <em>Linguistics and Philosophy</em> and <em>Natural Language Semantics</em>.</p></li></ul></section>
<section class="cv-section"><h2>Teaching and graduate supervision</h2><p>Teaching in linguistics, philosophy, and cognitive science at undergraduate and graduate levels. Chair or co-chair of 16 completed PhD dissertations through 2026. Graduate advisor and graduate studies committee chair, UT Austin Linguistics (2022–2025); graduate advisor, Human Dimensions of Organizations (2012–2017).</p></section>
</div></main></body></html>"""
output.with_name('cv.html').write_text(cv_header+cv_body)
clams_header=about_header.replace('David Beaver – About me</title>','David Beaver – CLaMS</title>').replace('David Beaver: academic appointments, biography, and research interests.','Center for Language, Meaning, and Society at the University of Graz.').replace('href="about.html" aria-current="page"','href="about.html"').replace('href="clams.html">CLaMS','href="clams.html" aria-current="page">CLaMS')
clams_body="""<main class="shell" data-page="clams"><div class="about-layout">
<section class="about-section"><article class="news-block lead"><p><strong>We are hiring</strong> a postdoctoral researcher in semantics and pragmatics at CLaMS, University of Graz. The full-time position is for two years, with an anticipated start around mid-March 2027. Applications close <strong>1 February 2027</strong>. <a href="https://jobs.uni-graz.at/en/jobs/c34626b0-e05e-4582-b7df-b3c16f88ca01">Job details and application</a>.</p></article></section>
<section class="about-section"><h2>Center for Language, Meaning, and Society (CLaMS)</h2>
<p><strong>A hub for the study of meaning in linguistic and social structures</strong></p>
<p>At the Center for Language, Meaning, and Society at the University of Graz, we ask how meaning is put together and pulled apart, how it varies across speakers, how it changes over time, how it enables people to coordinate their actions, and how it both shapes and is shaped by the communities in which languages are embedded. Within linguistics, our work centers on the subfields of semantics and pragmatics, and includes also aspects of sociolinguistics and historical linguistics, but the work of the center also draws on work from cognitive science, philosophy of language, sociology, and political science.</p>
<p>CLaMS is engaged with addressing questions both small and large. Some concern the quiet work done by small pieces of language: a discourse particle that softens or sharpens a request, an intensifier like <em>very</em>, or an intonation that gives clues about which question is being answered. Others have to do with a larger perspective, such as the recurrent paths by which grammatical meanings arise and evolve or how multilingual cultures could have influenced grammatical features in particular languages. And still others concern public life: what is taken for granted in speech communities, how political speech can bring together or polarize, and how much language communicates beyond what is literally said. We address these questions using formal methods alongside texts, large corpora, and computational models.</p>
<p>Take something as small as the word <em>the</em>. Superficially, it just seems to help identify the things we’re talking about, whether <em>the window</em>, <em>the sky</em>, or <em>the first time we met</em>. But descriptions like <em>the English have</em> (or <em>the Englishman has</em>) <em>an interesting taste in sausages</em> have a distancing effect, and are often used to stereotype, and <em>the</em> combined with a noun representing someone’s religion often sounds insulting even before anything more has been said. We study how language conveys such attitudes, how these unfold in interpersonal interactions, and what social and political consequences linguistic choices can carry, connecting basic questions in linguistic theory with issues that matter beyond it. Through workshops, research meetings, and joint projects, CLaMS hopes to bring together researchers from across disciplines, as a place for fruitful exchange and the collaborative development of ideas.</p>
<p class="about-links"><a href="https://online.uni-graz.at/kfu_online/wbForschungsportal.cbShowPortal?pOrgNr=24061">CLaMS at the University of Graz</a></p></section>
</div></main>
</body></html>"""
output.with_name('clams.html').write_text(clams_header+clams_body)
# Canonical public URL is configurable when the site moves to a custom domain.
base=os.environ.get('PUBLIC_SITE_URL','https://profbeaver.github.io/David-Beaver-Publications/').rstrip('/')+'/'
person={"@context":"https://schema.org","@type":"Person","@id":base+"#david-beaver","name":"David I. Beaver","alternateName":"David Beaver","url":base,"jobTitle":"Professor of Cognitive Science, Linguistics, and Philosophy; Director of CLaMS","affiliation":{"@type":"CollegeOrUniversity","name":"University of Graz"},"sameAs":["https://scholar.google.com/citations?user=hwZU5D4AAAAJ&hl=en","https://experts.utexas.edu/david_beaver"]}
pages=['index.html','publications.html','about.html','news.html','cv.html','clams.html']
for name in pages:
    f=output.with_name(name); markup=nav_links(f.read_text())
    # Keep readers on the site when opening publisher, archive, and other external links.
    markup=re.sub(r'(<a\b[^>]*\bhref="https?://[^"]+"[^>]*)(>)',r'\1 target="_blank" rel="noopener noreferrer"\2',markup)
    canonical=base+('' if name=='index.html' else name)
    seo=f'<link rel="canonical" href="{ESC(canonical)}"><meta property="og:url" content="{ESC(canonical)}">'
    if name in ['index.html','about.html']:
        seo+='<script type="application/ld+json">'+json.dumps(person,ensure_ascii=False).replace('<','\u003c')+'</script>'
    f.write_text(markup.replace('</head>',seo+'</head>',1))
output.with_name('sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+ESC(base+('' if n=='index.html' else n))+'</loc></url>\n' for n in pages+['David-Beaver-CV.pdf'])+'</urlset>\n')
output.with_name('robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+base+'sitemap.xml\n')
print(f'Built: {len(booklist)} authored books, {len(edited)} edited volumes, {len(data)} records, About, News and CV pages.')
