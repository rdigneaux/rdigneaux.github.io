"""Alternative à quarto render sur un poste équipé de Pandoc."""
from pathlib import Path
from rubriques import markdown
for folder in ('pages','agregation','kholles'):
    for path in Path(folder).glob('*.qmd'):
        if not path.name.startswith('_'):
            dest=Path('_fragments')/path.with_suffix('.html')
            dest.parent.mkdir(exist_ok=True,parents=True)
            dest.write_text('<body>'+markdown(path)+'</body>')
import assembler
