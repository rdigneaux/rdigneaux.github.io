const one = selector => document.querySelector(selector);
const all = selector => [...document.querySelectorAll(selector)];
const text = (en,fr) => document.documentElement.lang === 'fr' ? fr : en;

let page = one('main article');
// Measure the natural formula width against its paragraph. Observing each
// formula would feed the layout change caused by .wide back into the observer.
function fitMath() {
  const sizes = [];
  for (const el of page.querySelectorAll('.math.inline')) {
    const math = el.querySelector('mjx-container');
    const parent = el.closest('p,li,td,th,h1,h2,h3') || el.parentElement;
    if (!math || !parent.clientWidth) continue;
    const css = getComputedStyle(parent);
    const available = parent.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight);
    const punctuation = el.querySelector('.math-punctuation');
    const width = math.getBoundingClientRect().width + (punctuation?.getBoundingClientRect().width || 0);
    sizes.push([el, width > available + 1]);
  }
  for (const [el, wide] of sizes) el.classList.toggle('wide', wide);
}
let lastWidth = 0;
const inlineSizes = new ResizeObserver(([entry]) => {
  if (entry.contentRect.width === lastWidth) return;
  lastWidth = entry.contentRect.width;
  fitMath();
});
let mathQueue;
let restoreY = null;
function renderMath(page) {
  if (!mathQueue || page.dataset.math || !page.querySelector('.math')) return;
  page.dataset.math = 'pending';
  mathQueue = mathQueue.then(() => page.isConnected && MathJax.typesetPromise([page])).then(async () => {
    if (!page.isConnected) return;
    page.dataset.math = 'ready';
    inlineSizes.observe(page);
    await document.fonts.ready;
    if (!page.isConnected) return;
    fitMath();
    if (restoreY !== null) window.scrollTo(0, restoreY);
    else if (location.hash) navigate(true);
    restoreY = null;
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
one('.skip').onclick = event => {event.preventDefault(); one('main').focus();};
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
  if (page.dataset.math === 'ready') fitMath();
}
for (const b of all('[data-lang]')) b.onclick = () => {
  language(b.dataset.lang);
  try { localStorage.setItem('language',b.dataset.lang); } catch {}
};
const dialog = one('dialog');
one('main').addEventListener('click', event => {
  const b = event.target.closest('.cite');
  if (!b) return;
  dialog.querySelector('pre').textContent=b.dataset.bib;
  one('#copy').textContent = text('Copy citation','Copier la référence');
  dialog.showModal();
});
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

language(document.documentElement.lang);
if (location.hash) navigate(true);

// Les dossiers ne servent pas automatiquement index.html en lecture locale.
if (location.protocol === 'file:') {
  for (const link of all('a[href]')) {
    if (link.protocol === 'file:' && link.pathname.endsWith('/')) link.pathname += 'index.html';
  }
}

// Keep the header and controls mounted. Each destination is also a complete page.
if (/^https?:$/.test(location.protocol)) {
  const main = one('main');
  const menu = all('header a[href]');
  for (const link of menu) link.href = link.href; // Preserve URLs across directory levels.
  // Cached pages may reference another script revision with the same layout.
  const layoutVersion = main.dataset.layoutVersion || '1';
  const positions = new Map();
  let current = new URL(location.href);
  let entry = history.state?.entry ?? Math.random().toString(36);
  history.replaceState({entry}, '');
  history.scrollRestoration = 'manual';
  let pending;
  async function visit(url, back = false) {
    pending?.abort();
    const request = pending = new AbortController();
    const change = current.pathname !== url.pathname || current.search !== url.search;
    try {
      let doc, article, active, math;
      if (change) {
        const response = await fetch(url, {signal:request.signal});
        if (!response.ok || response.redirected) throw Error('Navigation');
        doc = new DOMParser().parseFromString(await response.text(), 'text/html');
        if (request.signal.aborted) return;
        article = doc.querySelector('main article[data-page]');
        const selected = doc.querySelector('nav [aria-current]');
        const href = new URL(selected.getAttribute('href'), url).href;
        active = menu.find(a => a.closest('nav') && a.href === href);
        if (!article || !active || (article.closest('main').dataset.layoutVersion || '1') !== layoutVersion)
          throw Error('Template changed');
        math = doc.getElementById('MathJax-script');
      }
      positions.set(entry, scrollY);
      if (!back) history.pushState({entry:Math.random().toString(36)}, '', url);
      entry = history.state?.entry;
      current = url;
      if (change) {
        dialog.close();
        inlineSizes.disconnect();
        lastWidth = 0;
        const old = page;
        if (mathQueue) mathQueue = mathQueue.then(() => MathJax.typesetClear([old]));
        page = document.importNode(article, true);
        main.replaceChildren(page);
        one('nav [aria-current]')?.removeAttribute('aria-current');
        active.setAttribute('aria-current','page');
        document.title = doc.title;
        for (const selector of ['link[rel=canonical]', 'meta[name=description]', 'meta[property="og:title"]', 'meta[property="og:description"]', 'meta[property="og:url"]']) {
          const next = doc.querySelector(selector);
          if (next) one(selector)?.replaceWith(next);
        }
        if (math && !one('#MathJax-script')) {
          const script = document.createElement('script');
          script.id = math.id;
          script.src = new URL(math.getAttribute('src'), url);
          script.onerror = () => { script.remove(); if (page.querySelector('.math')) location.reload(); };
          document.head.append(script);
        }
      }
      restoreY = back ? positions.get(entry) ?? null : null;
      navigate(restoreY === null);
      if (restoreY !== null) {
        main.focus({preventScroll:true});
        window.scrollTo(0,restoreY);
        if (!page.querySelector('.math') || page.dataset.math === 'ready') restoreY = null;
      }
    } catch (error) {
      if (!request.signal.aborted) {
        if (location.href === url.href) location.reload();
        else location.assign(url);
      }
    }
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (!link || link.target || link.hasAttribute('download') || event.defaultPrevented ||
        event.button || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
    const url = new URL(link.href);
    if (url.origin !== location.origin || !url.pathname.endsWith('/') || url.search) return;
    event.preventDefault();
    if (url.href === current.href && location.href === current.href) {
      pending?.abort();
      restoreY = null;
      navigate(true);
    } else visit(url);
  });
  window.addEventListener('popstate', () => visit(new URL(location.href), true));
} else window.addEventListener('hashchange', () => navigate(true));

