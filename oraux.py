from pathlib import Path
from notations import script_letters
import tempfile,subprocess,re,shutil,hashlib

def planches():
    source=Path('pages/oraux-blancs.qmd').read_text()
    dest=Path('documents/oraux-blancs.pdf')
    stamp=Path('oraux.sha256')
    digest=hashlib.sha256((source+Path('notations.py').read_text()+Path(__file__).read_text()+Path('imprime.tex').read_text()).encode()).hexdigest()
    if dest.exists() and stamp.exists() and stamp.read_text()==digest:return
    parts=re.split('^## Planche ',source,flags=re.M)[1:]
    body='\n\n'.join('## Planche '+s for s in parts)
    cmd=['quarto','pandoc'] if shutil.which('quarto') else ['pandoc']
    tex=subprocess.check_output(cmd+['-f','markdown-auto_identifiers','-t','latex','--template=imprime.tex','-V','rubrique=MP*'],input=body,text=True)
    tex=script_letters(tex)
    tex=tex.replace(r'\subsubsection{',r'\vspace{12pt}\chap{')
    tex=tex.replace(r'\subsection{',r'\newpage\titre{Oraux blancs — ').replace(r'\newpage\titre',r'\titre',1)
    tex=tex.replace('11pt','12pt').replace(r'\begin{document}',r'\begin{document}\setlength{\parskip}{7pt}')
    header=tex[tex.index(r'{\small\textsc'):tex.index(r'\titre{Oraux')]
    tex=tex.replace(r'\newpage\titre',r'\newpage '+header+r'\titre')
    with tempfile.TemporaryDirectory() as d:
        Path(d,'oraux.tex').write_text(tex)
        proc=subprocess.run(['pdflatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','oraux.tex'],cwd=d,stdout=subprocess.PIPE,text=True)
        if proc.returncode or 'Overfull' in proc.stdout or f'({len(parts)} pages,' not in proc.stdout:
            raise RuntimeError(proc.stdout[-1800:])
        dest.write_bytes(Path(d,'oraux.pdf').read_bytes())
        stamp.write_text(digest)
