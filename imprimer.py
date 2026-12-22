import shutil
"""Construit les versions papier à partir des mêmes sources Quarto."""
from pathlib import Path
import tempfile, subprocess, re, sys
from concurrent.futures import ThreadPoolExecutor
out = Path("documents")
out.mkdir(exist_ok=True)
def build(f):
    path=str(f)
    theme='MP* · Orsay' if f.parent.name=='kholles' else 'Agrégation de mathématiques'
    tex=subprocess.check_output((["quarto","pandoc"] if shutil.which("quarto") else ["pandoc"])+[path,"-f","markdown-auto_identifiers","-t","latex","--template=imprime.tex","-V","rubrique="+theme],text=True)
    for old,new in (("subsubsection","exercice"),("subsection","chap"),("section","titre")):
        tex=tex.replace("\\"+old+"{","\\"+new+"{")
    tex=tex.replace("\u202f","~").replace("\u00a0","~")
    if f.parent.name=='kholles':
        for a,b in [('ℓ²',r'$\ell^2$'),('²',r'$^2$'),('π',r'$\pi$'),('′',r"$'$")]:
            tex=tex.replace(a,b)
        parts=re.split(r'(?=^\\(?:exercice|chap)\{)',tex,flags=re.M)
        tex=parts.pop(0)
        parts[-1]=parts[-1].split(r'\end{document}')[0]
        sub=''
        for block in parts:
            if block.startswith(r'\chap'):
                sub=block
                continue
            tex+='\\par\\addvspace{10pt}\\noindent\\begin{minipage}{\\linewidth}\n\\setlength{\\parskip}{3pt}\n'+sub+block.strip()+'\n\\end{minipage}\\par\n'
            sub=''
        tex+=r'\end{document}'
    if f.parent.name=='agregation':
        tex=tex.replace('□',r'\finpreuve')
        tex=tex.replace(r'\begin{document}',r'\let\anciengras\textbf\renewcommand{\textbf}[1]{\textcolor{rust}{\anciengras{#1}}}\begin{document}')
        if f.stem in {'newton','commutation','laplace','galton-watson'}:
            tex=tex.replace('vmargin=22mm','vmargin=17mm').replace(r'\parskip}{4pt}',r'\parskip}{3pt}')
        if f.stem=='galton-watson':
            tex=tex.replace('hmargin=22mm','hmargin=19mm')
        # Mesurer les équations hors texte et ajuster celles qui dépassent la ligne.
        pre,body=tex.split(r"\begin{document}",1)
        tex=pre+r"\begin{document}"+re.sub(r'\\\[(.*?)\\\]',lambda m:r'\equationlarge{'+m[1]+'}',body,flags=re.S)
        tex=tex.replace(r'\begin{document}',r'\begin{document}\sloppy')
    with tempfile.TemporaryDirectory() as folder:
        src=Path(folder)/f.with_suffix(".tex").name
        src.write_text(tex)
        proc=subprocess.run(["pdflatex","-no-shell-escape","-interaction=nonstopmode","-halt-on-error",src.name],cwd=folder,stdout=subprocess.PIPE,text=True,errors="replace")
        if proc.returncode:
            print(path,proc.stdout[-590:])
            return False
        for line in proc.stdout.splitlines():
            if 'Overfull' in line or 'Output written' in line or 'Large equation' in line or 'Missing character' in line: print(f.stem,line)
        (out/src.with_suffix('.pdf').name).write_bytes(src.with_suffix('.pdf').read_bytes())

    return True
if __name__=='__main__':
    files=[p for p in Path('agregation').glob('*.qmd') if p.stem!='agregation' and not p.name.startswith('_')]+[p for p in Path('kholles').glob('*.qmd') if p.stem!='kholles' and not p.name.startswith('_')]
    if len(sys.argv)>1:files=[p for p in files if p.stem in sys.argv[1:]]
    with ThreadPoolExecutor(max_workers=3) as pool:
        if not all(list(pool.map(build,files))):sys.exit(1)
