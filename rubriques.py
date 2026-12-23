from pathlib import Path
import re, subprocess, shutil, yaml
from html import escape

def data(name):
    return yaml.safe_load(Path('donnees',name+'.yml').read_text()) or []

def e(value):
    return escape(str(value))

def duo(en,fr):
    return f'<span lang="en">{e(en)}</span><span lang="fr">{e(fr)}</span>'

def link(label,url):
    if not url:
        return e(label)
    if not url.startswith(('https://','http://')):
        raise ValueError(url)
    return f'<a href="{e(url)}">{e(label)}</a>'

def event(r):
    return link(r['evenement'],r.get('lien'))+', '+e(r['lieu'])

def row(r):
    if 'these' in r:
        title='<em>'+e(r['these'])+'</em>'
        sub=duo('Supervisor','Direction')+' · '+link(r['direction'],r.get('lien'))
    else:
        title=e(r['titre']) if 'titre' in r else duo(r['en'],r['fr'])
        sub=event(r) if 'evenement' in r else e(r.get('lieu',''))
        if r.get('niveau'):sub=e(r['niveau'])+' · '+sub
        if r.get('duree'):
            sub+=' · '+e(r['duree'])
        if 'detail_fr' in r:
            sub+=' · '+duo(r['detail_en'],r['detail_fr'])
    return f'<p>{title}<small>{sub}</small></p>' if sub else f'<p>{title}</p>'

def ordered(name):
    rows=data(name)
    if name=='talks':
        rows.sort(key=lambda r:(int(str(r['annee'])[:4]),str(r.get('date',''))),reverse=True)
    return rows

def timeline(name):
    rows=[r for r in ordered(name) if r.get('web',True)]
    years={}
    if name=='cv':
        rows.sort(key=lambda r:str(r.get('periode',r['annee']))[:4], reverse=True)
    for r in rows:
        year=e(r.get('periode',r['annee']))
        if 'annee_fr' in r:
            year=duo(r['annee_en'],r['annee_fr'])
        item=row(r)
        if name=='cv' and ('court_fr' in r or 'sous_fr' in r):
            title=duo(r.get('court_en',r.get('en')),r.get('court_fr',r.get('fr')))
            sub=duo(r['sous_en'],r['sous_fr']) if 'sous_fr' in r else e(r['lieu'])
            if 'sous2_fr' in r:
                sub+='<br>'+duo(r['sous2_en'],r['sous2_fr'])
            item=f'<p>{title}<small>{sub}</small></p>'
        years.setdefault(year,[]).append(item)
    sections=''.join(f'<section class="year"><h3>{y}</h3><div>{"".join(items)}</div></section>' for y,items in years.items())
    content=Path('cadres',name+'.html').read_text().replace('@@LIGNES@@',sections)
    if name=='talks':
        content=content.replace('@@CONF@@',''.join('<li>'+event(c)+'</li>' for c in data('conferences') if c.get('web',True)))
    return content

def markdown(path):
    cmd=['quarto','pandoc'] if shutil.which('quarto') else ['pandoc']
    return subprocess.check_output(cmd+[str(path),'-f','markdown','-t','html5','--mathjax','--wrap=none'],text=True)

def publications(pages):
    contact=Path('cadres/contact.html').read_text()
    for key,value in data('contact').items():
        contact=contact.replace('@@'+key+'@@',e(value))
    pages['about']+=contact
    pages['research']+='<h2>'+duo('Preprints and papers','Prépublications et articles')+'</h2>'
    for i,r in enumerate(r for r in data('publications') if r.get('web',True)):
        arxiv=str(r.get('arxiv',''))
        url=r.get('lien') or ('https://arxiv.org/abs/'+arxiv if arxiv else '')
        links=link('arXiv' if arxiv else 'Article',url) if url else ''
        pdf=r.get('pdf') or ('https://arxiv.org/pdf/'+arxiv if arxiv else '')
        if pdf:
            links+=link('PDF',pdf)
        if r.get('bibtex'):
            links+='<button type="button" class="cite" data-bib="'+e(r['bibtex'])+'">BibTeX</button>'
        desc=duo(r['en']+' ',r['fr']+' ')
        if r.get('revue'):
            desc+='<em>'+e(r['revue'])+'</em>.'
        paper='<div class="paper"><h3>'+link(r['titre'],url)+'</h3><p>'+desc+'</p><div class="links">'+links+'</div></div>'
        if i==0:
            pages['about']+=paper
        pages['research']+='<div id="publication">'+paper+'</div>' if i==0 else paper
        if r.get('resume'):
            if not re.fullmatch('_[a-z0-9-]+',r['resume']):
                raise ValueError(r['resume'])
            pages['research']+=markdown(Path('pages',r['resume']+'.qmd'))

def sommaire(pages,sources,lessons):
    devs={s.stem for s in sources if s.parent.name=='agregation' and s.stem!='agregation'}
    groups=[data(k) for k in ('algebre','analyse','complements')]
    known=sum(groups,[])
    if len(set(known))!=len(known) or set(known)-devs:
        raise ValueError('Développement absent ou en double dans les listes')
    groups[2].extend(sorted(devs-set(known)))
    content=pages['agregation']
    for i,label in enumerate(('Algèbre','Analyse','Compléments')):
        lines=[]
        for slug in groups[i]:
            title=re.search(r'<h1[^>]*>(.*?)</h1>',pages[slug],re.S)[1]
            nums=' · '.join(dict.fromkeys(lessons.get(slug,[])))
            extra=f' <span class="numeros">{nums}</span>' if nums else ''
            lines.append(f'<p><a href="#{slug}">{title}</a>{extra}</p>')
        content=content.replace(f'<p>SOMMAIRE{i}</p>','\n'.join(lines)).replace('>'+label+'</a>',f'>{label} · {len(lines)}</a>',1)
    if len(groups[2])!=6 or any(k in lessons for k in groups[2]):
        content=content.replace("<p>Ces six développements ne figurent pas dans mon tableau de recasage.</p>","")
    pages['agregation']=content
    return groups
