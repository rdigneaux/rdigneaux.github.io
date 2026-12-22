const one = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const text = (en,fr) => document.documentElement.lang === 'fr' ? fr : en;

const page = one('main article');
// Keep initial loading independent of the number of exercises in the archive.
const inlineSizes = new ResizeObserver(entries => {
  const sizes = entries.filter(({target}) => target.clientWidth)
    .map(({target}) => [target, target.scrollWidth > target.clientWidth + 1]);
  for (const [formula, wide] of sizes) formula.classList.toggle('wide', wide);
});
let mathQueue;
function renderMath(page) {
  if (!mathQueue || page.dataset.math || !page.querySelector('.math')) return;
  page.dataset.math = 'pending';
  mathQueue = mathQueue.then(() => MathJax.typesetPromise([page])).then(async () => {
    page.dataset.math = 'ready';
    page.querySelectorAll('.math.inline').forEach(el => inlineSizes.observe(el));
    const hash = location.hash;
    if (!page.hidden && hash) {
      await document.fonts.ready;
      if (!page.hidden && hash === location.hash) navigate(true);
    }
  }).catch(error => {
    delete page.dataset.math;
    console.error(error);
  });
}
window.MathJax = {
  options: { enableMenu: false },
  chtml: { scale: 0.96 },
  startup: {
    typeset: false,
    ready() {
      MathJax.startup.defaultReady();
      mathQueue = MathJax.startup.promise;
      renderMath(page);
    }
  }
};
function navigate(move) {
  renderMath(page);
  const title=page.querySelector('h1 [lang="'+document.documentElement.lang+'"]');
  if (page.dataset.page==='about') document.title='Rafaël Digneaux · '+text('Mathematics','Mathématiques');
  else if(title) document.title='Rafaël Digneaux · '+title.textContent;
  all('.selected-row').forEach(t => t.classList.remove('selected-row'));
  const target = document.getElementById(location.hash.slice(1));
  if (target?.tagName==='TR') target.classList.add('selected-row');
  if (move) {
    one('main').focus({preventScroll:true});
    if (target) target.scrollIntoView({block:target.tagName==='TR'?'center':'start'});
    else window.scrollTo(0,0);
  }
}
window.addEventListener('hashchange',()=>navigate(true));
one('.skip').onclick = event => {event.preventDefault(); one('main').focus();};
for (const a of all('a[href^="#"]:not(.skip)')) a.addEventListener('click',event=>{
  if(location.hash === a.hash && !event.ctrlKey && !event.metaKey) { event.preventDefault(); navigate(true); }
});
const themeButton = one('#theme');
function updateThemeLabel(){
  const dark = document.documentElement.dataset.theme === 'dark';
  const label = dark ? text('Switch to light mode','Passer au mode clair')
                     : text('Switch to dark mode','Passer au mode sombre');
  themeButton.title = label;
  themeButton.setAttribute('aria-label', label);
}
themeButton.onclick = () => {
  const root = document.documentElement;
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  try { localStorage.setItem('theme',root.dataset.theme); } catch {}
  updateThemeLabel();
};
function language(lang) {
  document.documentElement.lang = lang;
  updateThemeLabel();
  for (const b of all('[data-lang]')) b.setAttribute('aria-pressed',String(b.dataset.lang === lang));
  navigate(false);
}
for (const b of all('[data-lang]')) b.onclick = () => {
  language(b.dataset.lang);
  try { localStorage.setItem('language',b.dataset.lang); } catch {}
};
const dialog = one('dialog');
for(const b of all('.cite')) b.onclick = ()=>{
  dialog.querySelector('pre').textContent=b.dataset.bib;
  one('#copy').textContent = text('Copy citation','Copier la référence');
  dialog.showModal();
};
one('#copy').onclick = async function(){
  try {
    await navigator.clipboard.writeText(dialog.querySelector('pre').textContent);
    this.textContent = text('Copied','Copié');
  } catch {
    const range = document.createRange();
    range.selectNodeContents(dialog.querySelector('pre'));
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    this.textContent = text('Press Ctrl+C or ⌘C','Appuyez sur Ctrl+C ou ⌘C');
  }
};

let saved='en';
try{if(localStorage.getItem('language')==='fr') saved='fr';}catch{}
language(saved);
if (location.hash) navigate(true);

// Les dossiers ne servent pas automatiquement index.html en lecture locale.
if (location.protocol === 'file:') {
  for (const link of all('a[href]')) {
    if (link.protocol === 'file:' && link.pathname.endsWith('/')) link.pathname += 'index.html';
  }
}
