"""Après le rendu Quarto, assembler les rubriques dans le cadre commun."""
from pathlib import Path
import re, html, shutil, zipfile

dest = Path('dist')
dest.mkdir(exist_ok=True)
shutil.copytree('assets',dest,dirs_exist_ok=True)
from rubriques import data, timeline, publications, sommaire
from papier import actualiser
template=Path("modele.html").read_text().replace('@@SITE@@',html.escape(data('contact')['url_site'].rstrip('/')))
from datetime import datetime
from zoneinfo import ZoneInfo
today=datetime.now(ZoneInfo("Europe/Paris")).date()
fr="janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
en="January February March April May June July August September October November December".split()
template=template.replace('@@ISO@@',today.isoformat()).replace('@@FR@@',f'{today.day} {fr[today.month-1]} {today.year}').replace('@@EN@@',f'{today.day} {en[today.month-1]} {today.year}')
sources=[p for d in ['pages','agregation','kholles'] for p in sorted(Path(d).glob('*.qmd')) if not p.name.startswith('_')]
# La cursive de MathJax ne couvre que les capitales.
def script_letters(content):
    content=re.sub(r'\\mathcal(?=\s*(?:\{\s*)?[A-Z])',r'\\mathscr',content)
    # Espaces matriciels. Préserver les groupes de permutations et les suites S_n.
    content=re.sub(r'\\mathfrak(?:\{M\}| M)(?=_)',r'\\mathscr{M}',content)
    content=content.replace(r'\mathrm{S}_n',r'\mathscr{S}_n')
    # Réutiliser la commande existante pour une capitale sans accolades.
    content=re.sub(r'(?:\\mathscr\s+|(?<![A-Za-z{]))([SH])(?=_n(?:\^\{\+\+?\})?\(\\mathbb)',r'\\mathscr{\1}',content)
    # Ne pas confondre les groupes orthogonaux avec les ouverts et les grands O.
    content=re.sub(r'\\mathscr(?:\{O\}| O)(?=_n\(\\mathbb|\([Eq]\))',r'\\mathrm{O}',content)
    return content.replace(r'\mathscr{SL}_2',r'\mathrm{SL}_2')

from cv import actualiser_cv
actualiser_cv()
from oraux import planches
planches()
actualiser(sources)
shutil.copytree('documents',dest/'documents',dirs_exist_ok=True)
pages={name:timeline(name) for name in ('cv','talks','teaching')}
for src in sources:
    slug=src.stem
    if not re.fullmatch('[a-z0-9-]+', slug) or slug in pages:
        raise ValueError(f'Identifiant de page invalide ou en double : {slug}')
    raw=(Path('_fragments')/src.with_suffix('.html')).read_text()
    content=re.search(r'<body[^>]*>(.*)</body>',raw,re.S)[1].strip()
    if not re.search(r'<h1[ >]',content):
        raise ValueError(f'Titre de niveau 1 manquant dans {src}')
    pages[slug]=script_letters(content)

publications(pages)
sources.extend(Path('pages',name+'.yml') for name in ('cv','talks','teaching'))

# Le tableau fournit aussi les liens de retour sur chaque fiche.
lessons={}
for number, cells in re.findall(r'<tr class="(?:even|odd)">\s*<td[^>]*>(\d{3})</td>(.*?)</tr>',pages['agregation'],re.S):
    for key in re.findall(r'href="#([a-z0-9-]+)"', cells):
        if key not in pages:
            raise ValueError(f'Leçon {number} : fiche absente ({key})')
        lessons.setdefault(key,[]).append(number)

sommaire(pages,sources,lessons)
articles=[]
counts={}
for src in sorted(sources,key=lambda p:p.stem=='kholles'):
    slug=src.stem
    group=src.parent.name if src.parent.name!='pages' else slug
    content=pages[slug]
    # Namespaced headings allow cross-references even when titles recur.
    content=re.sub(r'(<h[1-6] )id="([^"]+)"',rf'\1id="{slug}-\2"',content)
    if group=='kholles' and slug!='kholles':
        items=[]
        def heading(m):
            level,title=m.groups()
            if level=='2':
                items.append([title,0])
                ref='section-'+str(len(items))
                return f'<h2 id="{slug}-{ref}">{title}</h2>'
            items[-1][1]+=1
            num=title.split('.')[0]
            return f'<h3 id="{slug}-ex-{num}"><a href="#{slug}/ex-{num}">{title}</a></h3>'
        content=re.sub(r'<h([23])[^>]*>(.*?)</h\1>',heading,content)
        rows=''.join(f'<li><a href="#{slug}/section-{i}">{t}</a><span>{n} exercice{"s" if n!=1 else ""}</span></li>' for i,(t,n) in enumerate(items,1))
        count=sum(n for t,n in items)
        counts[slug]=count
        index=f'<span>{count} exercices</span></p><ol class="chap-index">{rows}</ol>'
        intro=f'<div class="chap-intro">{count} exercices · MP* · Orsay</div>'
        content=content.replace('</h1>','</h1>'+intro,1)
        content+= f'<p><a class="retour" href="#kholles/chapitre-{slug}">← Sommaire des khôlles</a></p>'
        chapter=f'href="#{slug}"'
        pages['kholles']=re.sub('('+chapter+r'[^>]*>.*?</a>)</p>',lambda m:m[1]+index,pages['kholles'])
    if slug=='kholles':
        shortcuts=[]
        blocks=re.split(r'<h2 id="kholles-([^"]+)">([^<]+)</h2>', content)
        for i in range(1,len(blocks),3):
            ref,title,section=blocks[i:i+3]
            chapters=re.findall(r'<p><a href="#([a-z0-9-]+)">',section)
            total=sum(counts[c] for c in chapters)
            shortcuts.append(f'<a href="#kholles/{ref}">{title} · {total}</a>')
            blocks[i]=f'<h2 id="kholles-{ref}">{title}</h2>'
            blocks[i+1]=''
            for c in chapters:
                section=section.replace(f'<p><a href="#{c}">',f'<p id="kholles-chapitre-{c}"><a href="#{c}">')
            blocks[i+2]=section
        blocks[0]+='<div class="raccourcis"><p>'+''.join(shortcuts)+'</p></div>'
        content=''.join(blocks).replace('Voici les exercices',f'Voici les {sum(counts.values())} exercices',1)
    actions=[]
    if slug in ("kholles","ecrits","oraux-blancs"): actions.append('<a href="#prepa">← Prépa</a>')
    if group!=slug:
        back=f"kholles/chapitre-{slug}" if group=="kholles" else group
        actions.append(f'<a href="#{back}">← {dict(agregation="Agrégation",kholles="Khôlles")[group]}</a>')
    pdf=f'documents/{slug}.pdf'
    if slug!="kholles" and Path(pdf).is_file():
        actions.append(f'<a href="{pdf}" download>Télécharger le PDF</a>')
    if slug in lessons:
        actions.insert(1,'Leçons ' + ' · '.join(f'<a href="#agregation/lecon-{n}">{n}</a>' for n in lessons[slug]))
    if actions:
        content=content.replace('</h1>','</h1>\n<div class="outils">'+''.join(f'<span>{a}</span>' for a in actions)+'</div>',1)
    if slug=='agregation':
        content=re.sub(r'<tr class="(even|odd)">\s*<td[^>]*>(\d{3})</td>',r'<tr id="agregation-lecon-\2"><th scope="row">\2</th>',content)
    if group=='agregation' and slug!='agregation':
        content+='<p><a class="retour" href="#agregation">← Retour aux développements</a></p>'
    if slug in ("ecrits","oraux-blancs"): group="prepa"
    lang=' lang="fr-FR"' if group in ['agregation','kholles','prepa'] else ''
    hide='' if slug=='about' else ' hidden'
    if group=='kholles': group='prepa'
    articles.append(f'<article data-page="{slug}" data-group="{group}"{lang}{hide}>\n{content}\n</article>')
from routes import export
export(dest,template,sources,articles)
