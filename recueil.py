"""Recueil unique, construit avec les mêmes sources et le même ordre que le site."""
from pathlib import Path
import re, subprocess, tempfile
from imprimer import source_tex
from notations import script_letters

def recueil(groups, lessons, dest):
    sources = Path('agregation')
    labels = ['Algèbre', 'Analyse', 'Compléments']
    fiches = {}
    for slug in sum(groups, []):
        tex = source_tex(sources / (slug+'.qmd'))
        preamble, content = tex.split(r'\begin{document}',1)
        body = content.split(r'\end{document}')[0]
        heading = re.search(r'\\titre\{(.*?)\}\s*\n\n',body,re.S)[1]
        margins = re.search(r'\\geometry\{(.*?)\}',preamble)[1]
        fiches[slug] = heading, margins, body

    intro = (sources/'agregation.qmd').read_text()
    rows = [line.strip('|').split('|') for line in intro.splitlines() if re.match(r'^\|\s*\d{3}\s*\|',line)]
    assert rows and all(len(r)==5 for r in rows)
    # Convertir les cellules Markdown en une seule passe, formules comprises.
    cells = [x.strip() or 'VIDE' for row in rows for x in row]
    # Extraire les destinations avant Pandoc, dont la syntaxe LaTeX varie.
    targets = {}
    for i, cell in enumerate(cells):
        if i % 5 < 2 or cell == 'VIDE':
            continue
        link = re.fullmatch(r'\[(.+)\]\(#([a-z0-9-]+)\)', cell)
        if not link or link[2] not in fiches:
            raise ValueError(f'Lien de recasage invalide : {cell}')
        cells[i], targets[i] = link.groups()
    latex = subprocess.check_output(['pandoc','-f','markdown-auto_identifiers','-t','latex','--wrap=none'],
                                    input='\n\n'.join(cells),text=True)
    converted = script_letters(latex).strip().split('\n\n')
    assert len(cells)==len(converted)
    table = []
    for i in range(0,len(converted),5):
        row = [x if x!='VIDE' else '' for x in converted[i:i+5]]
        for j in range(2,5):
            if row[j]:
                row[j] = r'\hyperlink{dev-'+targets[i+j]+r'}{\textcolor{rust}{'+row[j]+'}}'
        table.append(row)

    preamble = re.sub(r'\\geometry\{.*?\}',lambda _:r'\geometry{hmargin=20mm,vmargin=20mm}',preamble)
    out = [preamble, r'''
\usepackage{array}
\hypersetup{pdftitle={Développements d’agrégation},pdfauthor={Rafaël Digneaux}}
\newcommand{\entete}{\noindent{\small\textsc{Rafaël Digneaux}\quad\href{https://rdigneaux.github.io/}{\textcolor{rust}{rdigneaux.github.io}}\hfill\textit{Agrégation de mathématiques}}\par
{\color{rust}\hrule}\vspace{9pt}}
\begin{document}\color{ink}\sloppy
''']
    for i,group in enumerate(groups):
        if i<2:
            if i: out.append(r'\clearpage')
            out.append(r'\pdfbookmark[0]{Sommaire '+labels[i]+'}{som'+str(i)+r'}\hypertarget{index'+str(i)+r'}{}\entete')
            out.append(r'\titre{Développements d’agrégation}')
            out.append(r'{\small Sommaire\quad\hyperlink{index0}{\textcolor{rust}{Algèbre}}\quad\hyperlink{index1}{\textcolor{rust}{Analyse et compléments}}\hfill Recasage\quad\hyperlink{tab1}{\textcolor{rust}{Algèbre}}\quad\hyperlink{tab2}{\textcolor{rust}{Analyse}}\par}')
        out.append(r'\chap{'+labels[i]+r'}\small\setlength{\parskip}{6pt}')
        for slug in group:
            title = fiches[slug][0]
            nums = ' · '.join(dict.fromkeys(lessons.get(slug,[])))
            out.append(r'\hyperlink{dev-'+slug+'}{'+title+r'}\quad{\footnotesize\color{rust}'+nums+r'}\enspace\dotfill\enspace\pageref{p-'+slug+r'}\par')
    for num in (1,2):
        section = [r for r in table if r[0].startswith(str(num))]
        for start in range(0,len(section),18):
            out.append(r'\clearpage\entete')
            if not start:
                out.append(r'\pdfbookmark[0]{Recasage '+labels[num-1]+'}{rec'+str(num)+r'}\hypertarget{tab'+str(num)+'}{}')
            out.append(r'\titre{Recasage · '+labels[num-1]+r'}')
            out.append(r'\hyperlink{index'+str(num-1)+r'}{\textcolor{rust}{Retour au sommaire}}\hfill Leçons '+section[start][0]+'–'+section[start:start+18][-1][0]+r'\par\bigskip')
            out.append(r'''\begingroup\small\setlength{\tabcolsep}{3pt}\renewcommand{\arraystretch}{1.55}
\begin{tabular}{@{}l*{1}{>{\raggedright\arraybackslash}p{43mm}}*{3}{>{\raggedright\arraybackslash}p{36mm}}@{}}
N° & Sujet & Dév. 1 & Dév. 2 & Dév. 3\\\hline''')
            for n,*cols in section[start:start+18]:
                out.append(r'\hypertarget{lecon-'+n+'}{'+n+'} & '+' & '.join(cols)+r'\\[4pt]')
            out.append(r'\end{tabular}\endgroup')
    for i,group in enumerate(groups):
        for slug in group:
            title,margins,body=fiches[slug]
            links = [r'\hyperlink{lecon-'+n+'}{'+n+'}' for n in dict.fromkeys(lessons.get(slug,[]))]
            nav = r'\hyperlink{index'+str(min(i,1))+r'}{Sommaire}'
            if links: nav += r'\quad '+ ' · '.join(links)
            body = body.replace(r'\textit{Agrégation de mathématiques}',r'\textcolor{rust}{'+nav+'}',1)
            out.append(r'\newgeometry{'+margins+r'}\hypertarget{dev-'+slug+r'}{}\phantomsection\label{p-'+slug+'}')
            out.extend([r'\begingroup\normalsize\setlength{\parskip}{7pt}', body, r'\endgroup'])
    out.append(r'\end{document}')
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'developpements.tex'
        path.write_text('\n'.join(out))
        for _ in range(2):
            proc=subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode',path.name],cwd=tmp,stdout=subprocess.PIPE,text=True,errors='replace')
            if proc.returncode: raise RuntimeError(proc.stdout[-1200:])
        if 'undefined references' in proc.stdout: raise ValueError('Références incomplètes')
        print([l for l in proc.stdout.splitlines() if 'Overfull' in l or 'Output written' in l])
        (dest/'documents/developpements.pdf').write_bytes(path.with_suffix('.pdf').read_bytes())
