#!/usr/bin/env python3
"""Build a portable static publications site from the canonical YAML bibliography.
Usage: python build_site.py [publications_links_cleaned.yaml] [index.html]
Also writes about.html in the same directory.
Requires PyYAML (build time only). No JavaScript or network dependency for reading the list.
"""
import html, sys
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
def pubcard(p,i):
    themes=p.get('themes') or []
    tags=''.join(f'<span>{ESC(t)}</span>' for t in themes)
    return f'<article class="publication" id="publication-{i}" data-type="{ESC(kind(p))}" data-year="{ESC(year(p))}" data-status="{ESC(p.get("status",""))}" data-themes="{ESC("|".join(themes))}"><div class="date">{ESC(status(p))}</div><div><h3>{title(p)}</h3><p class="byline">{"Edited by " if kind(p)=="edited-volume" else ""}{authors(p)}</p><p class="citation">{venue(p)}</p><div class="details"><span class="type">{ESC(labels.get(kind(p),kind(p)))}</span>{link(p)}</div><div class="themes">{tags}</div></div></article>'
def options(vals):
    return ''.join(f'<option value="{ESC(v)}">{ESC(label)}</option>' for v,label in vals)
types=sorted(set(kind(p) for p in data),key=lambda x:labels.get(x,x))
themes=sorted({t for p in data for t in p.get('themes') or []})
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
header{background:#173942;color:#fff;padding:39px 0 32px}.identity{display:flex;justify-content:space-between;align-items:end;gap:26px}.identity h1{font-family:Georgia,serif;font-size:clamp(2rem,4vw,3.3rem);line-height:1.04;font-weight:normal;margin:0 0 12px}.identity p{font-size:1.03rem;color:#d4e5e7;margin:0;max-width:640px}nav{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:5;box-shadow:0 2px 6px #17394209}.tabs{display:flex;flex-wrap:wrap;gap:12px;padding-top:14px;padding-bottom:14px;align-items:center}.tab{display:inline-block;text-decoration:none;padding:10px 24px;font-weight:720;border:1px solid var(--accent);border-radius:5px}.tab[aria-current="page"]{background:var(--accent);color:white}.tab:hover{box-shadow:0 0 0 2px #0f666629}.tab.count{margin-left:auto}
main{padding-top:38px!important;padding-bottom:64px!important}h2{font:normal clamp(1.7rem,3vw,2.4rem)/1.2 Georgia,serif;margin:0 0 23px}h3{font:normal 1.36rem/1.28 Georgia,serif;margin:0 0 10px}.section-heading{display:flex;align-items:center;justify-content:space-between;gap:24px}.all-cta{font-weight:700}.books-heading{margin-top:38px}.book-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.book-card{background:white;border:1px solid var(--line);border-radius:8px;padding:27px 28px;display:flex;gap:30px;align-items:center;min-height:180px}.book-card.featured{background:#e8f1ef;border-color:#cddfda;padding:28px 36px;margin-bottom:18px;min-height:290px}.featured h3{font-size:clamp(1.75rem,4vw,2.75rem);max-width:590px}.book-card .cover{width:112px;height:auto;box-shadow:0 8px 18px #172e3526;border-radius:2px;flex-shrink:0}.book-card.featured .cover{width:148px}.meta{color:var(--muted);font-weight:650;font-size:.88rem;margin:0 0 10px}.byline{font-size:1rem;margin:0 0 10px;color:#30454b}.pub-link{display:inline-block;font-weight:650;font-size:.95rem;margin-top:8px}.citation{color:var(--muted);margin:0 0 6px}.pub-filters{background:white;padding:22px;border:1px solid var(--line);border-radius:8px;display:grid;grid-template-columns:2fr 1.1fr 1.4fr 1fr;gap:12px;align-items:end}.field{display:flex;flex-direction:column;gap:5px;font-weight:650;font-size:.85rem}.field input,.field select{font:inherit;font-size:1rem;background:#fff;color:var(--ink);padding:10px 11px;border:1px solid #aebdc0;border-radius:4px;width:100%;min-width:0}.filter-status{display:flex;justify-content:space-between;align-items:center;margin:14px 0 10px;color:var(--muted);font-size:.92rem}.reset{font:inherit;background:none;border:0;text-decoration:underline;color:var(--accent);font-weight:650;cursor:pointer}.publication{display:grid;grid-template-columns:82px 1fr;gap:15px;background:white;border-bottom:1px solid var(--line);padding:22px 22px}.publication:first-child{border-radius:7px 7px 0 0}.publication:last-child{border-radius:0 0 7px 7px}.publication h3{font-family:inherit;font-weight:650;font-size:1.08rem;line-height:1.45;margin-bottom:5px}.date{font-weight:700;color:var(--accent);font-size:1rem}.details{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;font-size:.86rem}.type{font-weight:650;color:var(--muted)}.themes{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.themes span{font-size:.78rem;color:#345459;background:#eef3f1;padding:2px 8px;border-radius:4px}.empty{padding:28px;background:white;text-align:center}.no-js-note{color:var(--muted)}[hidden]{display:none!important}.js #all-publications{display:none}.js.all-view #books{display:none}.js.all-view #all-publications{display:block}.js #all-publications:focus{outline:none}.js .no-js-note{display:none}html:not(.js) .pub-filters,html:not(.js) .filter-status{display:none}.book-bottom{text-align:center;margin:32px 0 0}.book-bottom .tab{background:var(--accent);color:white}
@media(max-width:740px){.shell{padding-left:20px;padding-right:20px}.identity{align-items:flex-start;display:block}.book-grid{grid-template-columns:1fr}.book-card.featured{padding:25px;gap:20px}.book-card .cover{width:96px}.book-card.featured .cover{width:110px}.pub-filters{grid-template-columns:1fr 1fr}.field:first-child{grid-column:span 2}.publication{grid-template-columns:1fr;padding:20px}.section-heading{flex-wrap:wrap}main{padding-top:28px!important}.tab{padding:10px 17px}}@media(max-width:370px){.book-card .cover,.book-card.featured .cover{width:82px}.book-card{padding:18px}.book-card.featured{padding:17px;gap:12px}.tabs{gap:7px}.tab{padding:8px 11px}}
.about-layout{max-width:820px}.about-role{background:#e8f1ef;border:1px solid #cddfda;border-radius:8px;padding:27px 32px;margin:0 0 34px}.about-role h3{font-size:clamp(1.45rem,3vw,2rem);line-height:1.25;margin:0 0 10px}.about-role p{margin:8px 0}.about-section{margin:0 0 35px}.about-section h2{margin-bottom:14px}.about-section p{margin:0 0 16px}.about-links{display:flex;flex-wrap:wrap;gap:10px 24px;font-weight:650}@media(max-width:740px){.about-role{padding:22px}}
</style><script>document.documentElement.classList.add('js');if(location.hash==='#all-publications')document.documentElement.classList.add('all-view');</script></head>
<body><header><div class="shell identity"><div><h1>David Beaver</h1><p>Research on meaning, communication, and the social and political role of language.</p></div></div></header>
<nav aria-label="Site navigation"><div class="shell tabs"><a class="tab" id="books-tab" href="#books" aria-current="page">Books</a><a class="tab" id="all-tab" href="#all-publications">All publications</a><a class="tab" id="about-tab" href="about.html">About me</a></div></nav>
<main class="shell"><section id="books"><div class="section-heading"><h2>Authored books</h2><a class="all-cta" href="#all-publications">Browse all publications</a></div>
BOOK_CARDS
<h2 class="books-heading">Edited volumes</h2>
EDITED_CARDS
<div class="book-bottom"><a class="tab" href="#all-publications">Explore all publications</a></div></section>
<section id="all-publications"><div class="section-heading"><h2>All publications</h2></div>
<p class="no-js-note">The complete bibliography is listed below.</p>
<div class="pub-filters" role="search" aria-label="Filter publications"><label class="field">Search<input id="search" type="search" placeholder="Title, author or venue"></label><label class="field">Type<select id="type"><option value="">All types</option>TYPE_OPTIONS</select></label><label class="field">Research theme<select id="theme"><option value="">All themes</option>THEME_OPTIONS</select></label><label class="field">Year<select id="year"><option value="">All years</option><option value="in-press">In press</option>YEAR_OPTIONS</select></label></div>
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
for key,val in {'BOOK_CARDS':book_html,'EDITED_CARDS':edited_html,'TYPE_OPTIONS':options([(x,labels.get(x,x)) for x in types]),'THEME_OPTIONS':options([(x,x) for x in themes]),'YEAR_OPTIONS':options([(x,x) for x in years]),'PUBLICATION_COUNT':str(len(data)),'PUBLICATIONS':''.join(pubcard(p,i) for i,p in enumerate(ordered,1))}.items():page=page.replace(key,val)
output=Path(sys.argv[2] if len(sys.argv)>2 else 'index.html')
output.write_text(page)
# Share the publication page's header, navigation and visual system.
about_header=page.split('<main class="shell">',1)[0].replace('David Beaver – Publications</title>','David Beaver – About me</title>').replace('Books and research publications of David Beaver. Browse by topic, publication type and year.','David Beaver: academic appointments, biography, and research interests.').replace('<script>document.documentElement.classList.add('+"'js'"+');if(location.hash==='+"'#all-publications'"+')document.documentElement.classList.add('+"'all-view'"+');</script>','').replace('href="#books" aria-current="page"','href="index.html#books"').replace('href="#all-publications">All publications','href="index.html#all-publications">All publications').replace('href="about.html">About me','href="about.html" aria-current="page">About me')
about_body="""<main class="shell"><div class="about-layout"><h2>About me</h2>
<div class="about-role"><h3>Director of the Center for Language, Meaning and Society (CLaMS)</h3><p><strong>Professor, University of Graz, Austria</strong></p><p>I also hold a professorship at the University of Texas at Austin (modified service).</p><p class="about-links"><a href="https://online.uni-graz.at/kfu_online/wbForschungsportal.cbShowPortal?pOrgNr=24061">CLaMS at the University of Graz</a><a href="https://experts.utexas.edu/david_beaver">UT Austin profile</a></p></div>
<section class="about-section"><h2>Biography</h2>
<p>I am a linguist and philosopher with a background in physics, philosophy, artificial intelligence and cognitive science. I studied physics and philosophy at the University of Bristol, and obtained an MSc in artificial intelligence and a PhD in cognitive science from the University of Edinburgh (1995).</p>
<p>Before joining the University of Texas at Austin in 2007, I spent nine years on the linguistics faculty at Stanford University. At UT Austin I have been a professor of linguistics and philosophy, and previously directed the Cognitive Science Program. In 2026 I joined the University of Graz as director of the newly established CLaMS, working with deputy director Ashwini Deo.</p>
<p>I am a founding editor of the journal <em>Semantics and Pragmatics</em>. My books include <em>Presupposition and Assertion in Dynamic Semantics</em> (2001), <em>Sense and Sensitivity</em> (2008, with Brady Clark), and <em>The Politics of Language</em> (2023, with Jason Stanley).</p></section>
<section class="about-section"><h2>Research and teaching</h2>
<p>My research and teaching focus on linguistic meaning, an area traditionally divided into semantics and pragmatics. I combine computational analysis of large text corpora, experimental research, and theoretical modeling drawing on logic and statistics.</p>
<p>Much of my work has concerned <strong>presupposition</strong> (how what we take for granted is reflected in what we say), <strong>anaphora</strong> (how expressions such as pronouns acquire their meaning from context), and <strong>information structure</strong>, including topic and focus (how intonation and other linguistic features indicate which question is being addressed and what the answer is).</p>
<p>I am also interested in the semantics of time and events, computational methods for identifying psychological and social features of texts and dialogues, and broader philosophical, psychological and computational questions in cognitive science.</p>
<p>More recently, I have explored how linguistic meaning is shaped by and helps shape social and political life. In particular, I am interested in how language coordinates people's beliefs, attitudes and actions, how it can divide them, and how its effects can extend beyond what speakers explicitly say. These questions are central to my work at CLaMS.</p></section>
<div class="about-links"><a href="index.html#books">Books</a><a href="index.html#all-publications">All publications</a><a href="https://scholar.google.com/citations?user=hwZU5D4AAAAJ&amp;hl=en">Google Scholar</a></div>
</div></main></body></html>"""
output.with_name('about.html').write_text(about_header+about_body)
print(f'Built: {len(booklist)} authored books, {len(edited)} edited volumes, {len(data)} records.')
