from pathlib import Path
from hashlib import sha256
import json,subprocess,sys

def actualiser(sources):
    cache=Path('empreintes.json')
    old=json.loads(cache.read_text()) if cache.exists() else {}
    template=Path('imprime.tex').read_bytes()+Path('imprimer.py').read_bytes()+Path('notations.py').read_bytes()
    current={p.stem:sha256(template+p.read_bytes()).hexdigest() for p in sources
             if p.parent.name in ('agregation','kholles') and p.parent.name!=p.stem}
    changed=[k for k,v in current.items() if old.get(k)!=v or not Path('documents',k+'.pdf').is_file()]
    if changed:
        subprocess.run([sys.executable,'imprimer.py',*changed],check=True)
    cache.write_text(json.dumps(current,indent=2,sort_keys=True)+'\n')
