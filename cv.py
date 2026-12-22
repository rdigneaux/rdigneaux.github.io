from pathlib import Path
import tempfile, subprocess, hashlib, json, re
from rubriques import data,ordered

def tex(s):
    return re.sub(r'([&%$#_{}])',r'\\\1',str(s)).replace('13ᵉ',r'13\textsuperscript{e}').replace('’',"'").replace('²',r'$^2$')

def link(url,label):
    return r'\href{'+url+'}{'+tex(label)+'}' if url else tex(label)

def build(lang):
    def tr(fr,en):return fr if lang=='fr' else en
    def text(r):return tex(r.get('titre') or r[lang])
    def rows(name):return [r for r in ordered(name) if r.get('cv',True)]
    lines=[]
    add=lines.append
    def section(fr,en):add(r'\rubrique{'+tr(fr,en)+'}')
    def entry(year,body):add(r'\ligneCV{'+tex(year)+'}{'+body+'}')
    def it(s):return r'\textit{'+tex(s)+'}'
    def group(name):
        g={}
        for r in rows(name):g.setdefault(str(r['annee']),[]).append(r)
        return g.items()
    br=r'\\'
    c=data('contact')
    extra=data('complement-cv')
    add(r'\entete{1}')
    add(link('mailto:'+c['mail'],c['mail'])+r'\hfill '+link(c['site'],tr('Site personnel','Personal website')))
    for kind in ['recherche','formation']:
        if kind=='recherche':section('Expériences de recherche','Research experience')
        else:section('Formation','Education')
        for r in rows('cv'):
            if r.get('section','formation')!=kind:continue
            body=r'\textbf{'+text(r)+'}'
            if r.get('lieu'):body+=' — '+tex(r['lieu'])
            if r.get('detail_'+lang):body+=br+tex(r['detail_'+lang])
            if r.get('sujet_'+lang):body+=br+it(r['sujet_'+lang])
            for note in r.get('notes_'+lang,[]):body+=br+tex(note)
            entry(r['annee'],body)
    section('Publications','Publications')
    for r in rows('publications'):
        body=(tex(r['auteurs'])+'. ' if r.get('auteurs') else '')+it(r['titre'])+'. '+tex(r.get('statut_'+lang,r[lang]))
        if r.get('revue'):body+=' '+it(r['revue'])+'.'
        if r.get('arxiv'):body+=' '+link('https://arxiv.org/abs/'+str(r['arxiv']),'arXiv:'+str(r['arxiv']))
        elif r.get('lien'):body+=' '+link(r['lien'],tr('Article','Paper'))
        add(body+r'\par')
    section('Travaux en cours','Work in progress')
    for r in extra['travaux']:
        if r.get('cv',True):add(tex(r['auteurs'])+'. '+it(r['titre'])+r'.\par\smallskip')
    section('Activités scientifiques','Academic activities')
    for r in extra['activites']:add(text(r)+r'\par')
    add(r'\newpage\entete{2}')
    section('Enseignements','Teaching')
    for year,items in group('teaching'):
        volume=extra['volumes'].get(year)
        parts=[it(volume[lang] if isinstance(volume,dict) else volume)] if volume else []
        for r in items:
            typ=r.get('format','')
            typ={'TD':tr('TD','Tutorials'),'TP':tr('TP','Labs'),'oral':''}.get(typ,typ)
            label=(typ+' '+r.get('niveau','')).strip()
            parts.append((label+' — ' if label else '')+text(r)+', '+tex(r['lieu']))
        entry(year,(br+'[1pt]').join(parts))
    section('Exposés scientifiques','Research talks')
    for year,items in group('talks'):
        parts=[]
        for r in items:
            name=r.get('evenement_'+lang,r['evenement'])
            duration=' ('+tex(r['duree'])+')' if r.get('duree') else ''
            parts.append(it(r['titre'])+duration+br+link(r.get('lien'),name)+', '+tex(r['lieu']))
        entry(year,(br+'[4pt]').join(parts))
    section('Conférences suivies','Conferences attended')
    for year,items in group('conferences'):
        entry(year,' · '.join(link(r.get('lien'),r['evenement'])+' ('+tex(r['lieu'])+')' for r in items))
    section('Langues et outils','Languages and tools')
    add(br.join([text(r) for r in extra['langues']]+[tex(extra['outils'])]))
    return Path('cv.tex').read_text().replace('@@BODY@@','\n'.join(lines))

def actualiser_cv():
    Path("documents").mkdir(exist_ok=True)
    cache=Path('cv-empreintes.json')
    hashes=json.loads(cache.read_text()) if cache.exists() else {}
    for lang in ['fr','en']:
        body=build(lang)
        digest=hashlib.sha256(body.encode()).hexdigest()
        dest=Path('documents/cv-'+lang+'.pdf')
        if dest.exists() and hashes.get(lang)==digest:continue
        with tempfile.TemporaryDirectory() as d:
            Path(d,'cv.tex').write_text(body)
            proc=subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','cv.tex'],cwd=d,stdout=subprocess.PIPE,text=True)
            if proc.returncode:raise RuntimeError(proc.stdout[-950:])
            print(lang,[line for line in proc.stdout.splitlines() if 'Overfull' in line or 'Output written' in line])
            dest.write_bytes(Path(d,'cv.pdf').read_bytes())
            hashes[lang]=digest
    cache.write_text(json.dumps(hashes,indent=2)+'\n')

if __name__=='__main__':actualiser_cv()
