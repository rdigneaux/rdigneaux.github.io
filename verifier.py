from pathlib import Path
import re,urllib.parse as u
pages={p.resolve():p.read_text() for p in Path('dist').rglob('index.html')}
assert pages and Path("dist/index.html").is_file()
count=0
for p,s in pages.items():
 assert s.count('aria-current="page"')==1 and s.count('<article ')==1 and ' hidden>' not in re.search('<article .*?>',s)[0],p
 for link in re.findall('(?:href|src)="(.*?)"',s):
  url=u.urlsplit(link)
  if url.scheme:continue
  t=(p.parent/url.path).resolve() if url.path else p
  if t.is_dir():t=t/'index.html'
  assert t.exists(),(p,link)
  if url.fragment:assert 'id="'+url.fragment+'"' in pages[t],(p,link)
  count+=1
print(count,len(pages),len({re.search('<title>(.*?)</title>',s)[1] for s in pages.values()}),sum(s.count('class="math ') for s in pages.values()))
