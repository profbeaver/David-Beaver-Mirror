#!/usr/bin/env python3
"""Build a public academic CV with the complete website bibliography.
Usage: python build_cv.py [publications_links_cleaned.yaml] [dist/cv.html]
Run build_site.py first. Requires PyYAML, lxml and ReportLab.
"""
from pathlib import Path
from html import escape
import sys
import yaml
from lxml import html
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, KeepTogether, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab import rl_config
rl_config.invariant = 1

data = yaml.safe_load(Path(sys.argv[1] if len(sys.argv)>1 else 'publications_links_cleaned.yaml').read_text())
web = Path(sys.argv[2] if len(sys.argv)>2 else 'dist/cv.html')
soup = html.fromstring(web.read_text())
output=web.with_name('David-Beaver-CV.pdf')
font_dir=Path('/usr/share/fonts/truetype/dejavu')
if (font_dir/'DejaVuSans.ttf').is_file():
    for name,file in [('CV','DejaVuSans.ttf'),('CV-Bold','DejaVuSans-Bold.ttf'),('CV-Italic','DejaVuSans-Oblique.ttf'),('CV-BoldItalic','DejaVuSans-BoldOblique.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(font_dir/file)))
    pdfmetrics.registerFontFamily('CV',normal='CV',bold='CV-Bold',italic='CV-Italic',boldItalic='CV-BoldItalic')
    FONT,BOLD='CV','CV-Bold'
else:
    FONT,BOLD='Helvetica','Helvetica-Bold'
navy=colors.HexColor('#1e353a')
accent=colors.HexColor('#185b54')
body=ParagraphStyle('Body',fontName=FONT,fontSize=9.4,leading=13,textColor=navy,spaceAfter=5)
heading=ParagraphStyle('Heading',fontName=BOLD,fontSize=12.4,leading=16,textColor=accent,spaceBefore=13,spaceAfter=6,keepWithNext=True)
title=ParagraphStyle('Title',fontName=BOLD,fontSize=25,leading=30,textColor=navy,spaceAfter=8)
entries=ParagraphStyle('Entry',parent=body,leftIndent=13,firstLineIndent=-13,spaceAfter=6)
pubheading=ParagraphStyle('Publication type',parent=heading,fontSize=11.2,leading=15)
story=[Paragraph('David I. Beaver',title),Paragraph('Curriculum vitae',heading),Paragraph('Director, Center for Language, Meaning and Society (CLaMS)<br/>Professor of Cognitive Science, Linguistics, and Philosophy, University of Graz<br/>Professor Emeritus, University of Texas at Austin<br/><link href="mailto:david.beaver@uni-graz.at" color="#185b54">david.beaver@uni-graz.at</link> &nbsp;·&nbsp; <link href="https://scholar.google.com/citations?user=hwZU5D4AAAAJ&amp;hl=en" color="#185b54">Google Scholar</link>',body)]
for section in soup.xpath('//section[contains(@class, "cv-section")]'):
    name=section.find('h2').text_content().strip()
    if section.get('id') == 'speaker-bio' or name == 'Selected books': continue
    section_start=len(story)
    story.append(Paragraph(escape(name),heading))
    for el in section.xpath('./p'):
        if el.tag=='p' and 'print-hide' not in el.get('class','').split():
            story.append(Paragraph(escape(el.text_content().strip()),body))
    for li in section.xpath('.//li'):
        date=li.xpath('./span')[0].text_content().strip()
        desc=li.find('p').text_content().strip()
        story.append(Paragraph('<b>'+escape(date)+'</b> &nbsp; '+escape(desc),entries))
    if name in ['Selected funded research','Selected professional service','Education']: story[section_start:]=[KeepTogether(story[section_start:])]
story += [Spacer(1,14),Paragraph('Publications',heading),Paragraph('Bibliography by publication type, with the most recent entries first. Links are provided where available. In-press and preprint items are identified separately from published work.',body)]
groups=[('book','Authored books'),('edited-volume','Edited volumes'),('article','Journal articles'),('book-chapter','Book chapters'),('handbook-chapter','Handbook chapters'),('conference-paper','Conference proceedings'),('preprint','Preprints'),('media','Media and other public writing')]
def joined(x):
    return ', '.join(map(str,x)) if isinstance(x,list) else str(x or '')
def citation(p):
    stat='in press' if p.get('status')=='in press' else str(p.get('year') or 'n.d.')
    dest=[]
    if p.get('journal'): dest.append('<i>'+escape(p['journal'])+'</i>'+(' '+escape(str(p['volume'])) if p.get('volume') else '')+('('+escape(str(p['issue']))+')' if p.get('issue') else ''))
    if p.get('book'): dest.append('In <i>'+escape(p['book'])+'</i>')
    if p.get('editors') or p.get('editor'): dest.append('ed. '+escape(joined(p.get('editors') or p.get('editor'))))
    for k in ['publisher','location','source','date','pages']:
        if p.get(k): dest.append(escape(str(p[k])))
    t=escape(p['title'])
    u=p.get('link') or ('https://doi.org/'+str(p['doi']) if p.get('doi') else '')
    if u.startswith(('https://','http://')): t='<link href="'+escape(u,quote=True)+'" color="#185b54">'+t+'</link>'
    if p.get('type') in ['book','edited-volume']: t='<i>'+t+'</i>'
    return escape(joined(p['authors']))+(' (eds.)' if p.get('type')=='edited-volume' else '')+'. '+escape(stat)+'. '+t+('. '+', '.join(dest) if dest else '')+'.'
for typ,label in groups:
    pubs=sorted([p for p in data if p.get('type')==typ],key=lambda p:(p.get('status')=='in press',int(p.get('year') or 0)),reverse=True)
    if not pubs: continue
    story.append(KeepTogether([Paragraph(label,pubheading),Paragraph(citation(pubs[0]),entries)]))
    for p in pubs[1:]: story.append(KeepTogether([Paragraph(citation(p),entries)]))
assert sum(1 for p in data if p.get('type') in dict(groups))==len(data)
def footer(c,d):
    w,h=A4
    c.setStrokeColor(colors.HexColor('#cddbd6')); c.line(45,36,w-45,36)
    c.setFillColor(navy); c.setFont(FONT,8)
    c.drawString(45,24,'David I. Beaver  |  Curriculum vitae')
    c.drawRightString(w-45,24,str(d.page))
doc=SimpleDocTemplate(str(output),pagesize=A4,leftMargin=45,rightMargin=45,topMargin=40,bottomMargin=48,title='David I. Beaver - Curriculum vitae',author='David I. Beaver')
doc.build(story,onFirstPage=footer,onLaterPages=footer)
print(f'Built {output} with {len(data)} bibliographic records')
