import re,json,html
import xml.etree.ElementTree as ET
from rubriques import data

def route(p):
    slug=p.stem
    if slug=='about':return ''
    if slug=='miscellanees':return 'miscellaneous/'
    if slug in ('ecrits','oraux-blancs'):return 'prepa/'+slug+'/'
    if p.parent.name in ('agregation','kholles') and slug!=p.parent.name:
        return p.parent.name+'/'+slug+'/'
    return slug+'/'

def export(dest,template,sources,articles):
    routes={p.stem:route(p) for p in sources}
    assert len(set(routes.values()))==len(routes)==len(articles)
    site=data('contact')['url_site'].rstrip('/')+'/'
    names={'about':'Mathematics','research':'Research','cv':'Curriculum vitae','talks':'Talks','teaching':'Teaching','miscellanees':'Miscellaneous','alterne':'Simplicité de Aₙ','diagonalisables':'Dénombrement des matrices diagonalisables sur un corps fini','exp-sym':'Homéomorphisme de l’exponentielle sur les matrices symétriques réelles','inversion-fourier':'Inversion de Fourier dans L¹(ℝ)','irreductibles':'Polynômes irréductibles sur un corps fini','marche-aleatoire':'Marche aléatoire simple sur ℤᵈ','rotations':'Simplicité de SO₃(ℝ)','zeta':'Calcul des ζ(2k)'}
    descriptions={'oraux-blancs':'Planches d’oraux blancs de mathématiques en MP*, avec deux exercices par sujet et un PDF à imprimer.','about':'Rafaël Digneaux, PhD student at Université de Lille. Probability, rigidity of point processes, Riesz gases and statistical physics.','cv':'Education and PhD studies of Rafaël Digneaux. Full academic CV available in English and French.','talks':'Research talks by Rafaël Digneaux on point processes, Riesz gases and rigidity.','research':'Research interests, preprints and publications of Rafaël Digneaux in probability and statistical physics.','teaching':'Courses taught by Rafaël Digneaux, oral examination exercises and resources for the French agrégation.','prepa':'Exercices de khôlles de MP* et conseils pour les écrits des concours.','agregation':'Développements d’algèbre et d’analyse pour l’agrégation de mathématiques et tableau de recasage par leçon.','kholles':'Sommaire des exercices de khôlles de MP* par chapitre et sous-chapitre.','ecrits':'Conseils de rédaction et de gestion du temps aux écrits des concours de prépa.','miscellanees':'Books, music and science recommendations by Rafaël Digneaux.','blog':'Blog of Rafaël Digneaux.'}
    for article in articles:
        # Garder la ponctuation avec la formule que le navigateur affiche d'un bloc.
        article=re.sub(
            r'(<span class="math inline">[^<]*)</span>((?:\u00a0|\u202f|&nbsp;)?[,.;:!?\])…]+)',
            r'\1<span class="math-punctuation">\2</span></span>', article)
        slug,group=re.search('data-page="(.*?)" data-group="(.*?)"',article).groups()
        path=routes[slug]
        root='../'*path.count('/') or './'
        heading=re.search(r'<h1[^>]*>(.*?)</h1>',article,re.S)[1]
        name=names.get(slug,html.unescape(re.sub('<[^>]+>','',heading)))
        title=html.escape('Rafaël Digneaux · '+name)
        desc=html.escape(descriptions.get(slug,name+' — '+('Développement pour l’agrégation de mathématiques' if group=='agregation' else 'Exercices de khôlles de MP*')+' par Rafaël Digneaux. Version PDF disponible.'))
        url=html.escape(site+path)
        out=template.replace('<!-- ARTICLES -->',article.replace(' hidden>','>',1) if ' hidden>' in article.split('\n')[0] else article)
        # Pandoc signale les formules en ligne et centrées dans le HTML généré.
        has_math=re.search(r'<span class="math (?:inline|display)\b',article)
        math_script='<script defer src="mathjax/tex-chtml.js" id="MathJax-script"></script>'
        out=out.replace('<!-- MATHJAX -->',math_script if has_math else '')
        out=out.replace('Rafaël Digneaux · Mathematics',title,2)
        out=re.sub('<meta name="description" .*?>',lambda _:f'<meta name="description" content="{desc}">\n<meta property="og:description" content="{desc}">\n<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">',out)
        if group in ('prepa','agregation'):out=out.replace('<html lang="en">','<html lang="fr">')
        out=out.replace(' aria-current="page"','').replace('<a href="#'+group+'">','<a aria-current="page" href="#'+group+'">',1)
        def rewrite(m):
            key,_,anchor=m[1].partition('/')
            if key=='content':return m[0]
            target=routes[key]
            return 'href="'+(('' if key==slug and anchor else root+target)+('#'+key+'-'+anchor if anchor else ''))+'"'
        out=re.sub('href="#([^"]+)"',rewrite,out)
        out=re.sub(r'((?:src|href)=")(?=documents/|mathjax/|site\.js|style\.css|mark\.svg)',lambda m:m[1]+root,out)
        if not path:
            out=out.replace('</head>',"""<script>
const legacyRoutes = """+json.dumps(routes)+""";
function oldLink(){
 const [key,anchor]=location.hash.slice(1).split('/');
 if(Object.hasOwn(legacyRoutes,key)) location.replace('./'+legacyRoutes[key]+(location.protocol==='file:'?'index.html':'')+(anchor?'#'+key+'-'+anchor:''));
}
oldLink();
addEventListener('hashchange',oldLink);
</script></head>""")
        folder=dest/path
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'index.html').write_text(out)

    sitemap=ET.Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for path in sorted(routes.values()):
        url=ET.SubElement(sitemap,'url')
        ET.SubElement(url,'loc').text=site+path
    ET.ElementTree(sitemap).write(dest/'sitemap.xml', encoding='utf-8', xml_declaration=True)
