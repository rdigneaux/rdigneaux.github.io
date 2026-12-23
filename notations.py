"""Conventions partagées entre MathJax et LaTeX."""
import re

# La cursive de MathJax ne couvre que les capitales.
def script_letters(content):
    content=content.replace(r'\mathcal{l}', r'\ell').replace(r'\mathcal{o}', 'o')
    content=re.sub(r'\\mathcal(?=\s*(?:\{\s*)?[A-Z])',r'\\mathscr',content)
    # Espaces matriciels. Préserver les groupes de permutations et les suites S_n.
    content=re.sub(r'\\mathfrak(?:\{M\}| M)(?=_)',r'\\mathscr{M}',content)
    content=content.replace(r'\mathrm{S}_n',r'\mathscr{S}_n')
    # Réutiliser la commande existante pour une capitale sans accolades.
    content=re.sub(r'(?:\\mathscr\s+|(?<![A-Za-z{]))([SH])(?=_n(?:\^\{\+\+?\})?\(\\mathbb)',r'\\mathscr{\1}',content)
    # Ne pas confondre les groupes orthogonaux avec les ouverts et les grands O.
    content=re.sub(r'\\mathscr(?:\{O\}| O)(?=_n\(\\mathbb|\([Eq]\))',r'\\mathrm{O}',content)
    return content.replace(r'\mathscr{SL}_2',r'\mathrm{SL}_2')

