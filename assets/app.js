'use strict';
const $ = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const section = $('[data-mode]');
const mode = section?.dataset.mode;
const input = $('input[type=search]');
const cards = all('.card');
let saved = new Set();
try {
  saved = new Set(JSON.parse(localStorage.getItem('auto-store:preferiti') || '[]'));
} catch { /* Storage may be disabled. */ }

function updateSaved() {
  for (const button of all('.save')) {
    const active = saved.has(button.closest('[data-id]').dataset.id);
    button.setAttribute('aria-pressed', String(active));
    button.setAttribute('aria-label', (active ? 'Rimuovi dai preferiti ' : 'Salva ') +
      button.closest('[data-id]').querySelector('h1,h3').textContent);
  }
  $('#total').hidden = !saved.size;
  $('#total').textContent = saved.size;
}
updateSaved();
for (const button of all('.save')) {
  button.onclick = () => {
    const id = button.closest('[data-id]').dataset.id;
    if (saved.has(id)) saved.delete(id);
    else saved.add(id);
    try {
      localStorage.setItem('auto-store:preferiti', JSON.stringify([...saved]));
    } catch {
      $('#status').textContent = 'Memoria non disponibile. Preferiti validi solo su questa pagina.';
    }
    updateSaved();
    if (mode === 'saved') render();
  };
}

let filter = 'Tutti';
let limit = mode === 'home' ? 8 : Infinity;
const normalize = s => s.normalize('NFD').replace(/\p{M}/gu,'').toLowerCase().trim();
function render() {
  const query = mode === 'home' ? normalize(input.value) : '';
  let count = 0;
  for (const card of cards) {
    const matches = (filter === 'Tutti' || filter === card.dataset.category)
      && (mode !== 'saved' || saved.has(card.dataset.id))
      && normalize(card.dataset.search+' '+card.textContent).includes(query);
    card.hidden = !matches || ++count > limit;
  }
  $('#count').textContent = count + (count === 1 ? ' prodotto' : ' prodotti');
  $('#empty').hidden = count !== 0;
  $('#more').hidden = count <= limit;
  for (const el of all('[data-filter]')) {
    if (el.dataset.filter === filter) el.setAttribute('aria-current','true');
    else el.removeAttribute('aria-current');
  }
}
if (mode === 'home') {
  input.value = new URLSearchParams(location.search).get('q') || '';
  input.oninput = () => { limit = 8; render(); };
  $('form').onsubmit = event => {
    event.preventDefault();
    render();
    $('#catalogo').scrollIntoView();
  };
  for (const link of all('[data-filter]')) link.onclick = event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    filter = link.dataset.filter;
    limit = 8;
    render();
  };
  $('#more').onclick = () => {
    const next = cards.filter(c => !c.hidden).length;
    limit += 8;
    render();
    $('.zoom',cards[next]).focus({preventScroll:true});
  };
  $('#empty a').onclick = () => {
    input.value = '';
    filter = 'Tutti';
    history.replaceState(null,'',location.pathname);
    render();
  };
}
if (section) render();
if (mode === 'home' && input.value) $('#catalogo').scrollIntoView();

// One native dialog for the visible selection. No per-open event listeners.
const dialog = $('dialog');
let gallery, index, start;
function show(offset) {
  index = (index + offset + gallery.length) % gallery.length;
  const image = $('img',dialog);
  image.src = gallery[index].src;
  image.alt = gallery[index].alt;
  $('p',dialog).textContent = image.alt;
  $('span',dialog).textContent = (index + 1) + ' / ' + gallery.length;
  const thumbs = all('.thumbs button');
  thumbs.forEach((thumb,i) => thumb.setAttribute('aria-current',String(i===index)));
  if (dialog.open) thumbs[index].scrollIntoView({block:'nearest',inline:'nearest'});
  $('div',dialog).hidden = gallery.length < 2;
}
for (const button of all('.zoom')) button.onclick = () => {
  gallery = all('.zoom img').filter(img => !img.closest('[hidden]'));
  index = gallery.indexOf($('img',button));
  $('.thumbs').replaceChildren(...gallery.map((image,i) => {
    const thumb = document.createElement('button');
    thumb.setAttribute('aria-label',image.alt);
    const preview = new Image();
    preview.alt = '';
    preview.src = image.src.replace('.webp','-small.webp');
    thumb.append(preview);
    thumb.onclick = () => show(i-index);
    return thumb;
  }));
  dialog.showModal();
  show(0);
};
$('.close').onclick = () => dialog.close();
dialog.onclick = e => { if (e.target === dialog) dialog.close(); };
$('div button:first-child',dialog).onclick = () => show(-1);
$('div button:last-child',dialog).onclick = () => show(1);
dialog.onkeydown = e => {
  if (e.key === 'ArrowRight') show(1);
  if (e.key === 'ArrowLeft') show(-1);
};
dialog.ontouchstart = e => { start = e.touches[0].clientX; };
dialog.ontouchend = e => {
  const delta = e.changedTouches[0].clientX - start;
  if (Math.abs(delta) > 45) show(delta > 0 ? -1 : 1);
};
