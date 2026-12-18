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

// Each trigger owns its complete list, independent of filters and adjacent cards.
const dialog = $('dialog');
let slides = [], current = 0, touchStart;
function showSlide(index) {
  current = (index + slides.length) % slides.length;
  const {src, caption} = slides[current];
  const image = new Image(400, 320);
  image.draggable = false;
  image.alt = 'Illustrazione generata indicativa: ' + caption;
  image.src = src;
  $('img', dialog).replaceWith(image);
  $('output', dialog).textContent = (current + 1) + '/' + slides.length;
  $('.gallery-caption', dialog).textContent = caption;
}
for (const button of all('.zoom')) button.onclick = () => {
  const captions = JSON.parse(button.dataset.captions);
  slides = [$('img', button).src, ...button.dataset.views.split(' ')].map((src, i) => ({
    src, caption: button.dataset.title + ' · ' + captions[i]
  }));
  touchStart = null;
  showSlide(0);
  dialog.showModal();
  dialog.scrollTop = 0;
};
const closeButton = $('.close', dialog);
closeButton.onclick = () => dialog.close();
// A browser may suppress its compatibility click after a swipe.
closeButton.ontouchend = event => {
  if (event.touches.length || event.changedTouches.length !== 1) return;
  const point = event.changedTouches[0];
  if (document.elementFromPoint(point.clientX, point.clientY) === closeButton) {
    event.preventDefault();
    dialog.close();
  }
};
$('.prev', dialog).onclick = () => showSlide(current - 1);
$('.next', dialog).onclick = () => showSlide(current + 1);
dialog.onclick = event => {
  if (!event.target.closest('button, img')) dialog.close();
};
dialog.onkeydown = event => {
  if (event.key === 'ArrowRight') showSlide(current + 1);
  if (event.key === 'ArrowLeft') showSlide(current - 1);
};
dialog.ontouchstart = event => {
  touchStart = event.touches.length === 1 && event.target.matches('img') ? event.touches[0] : null;
};
dialog.ontouchcancel = () => { touchStart = null; };
dialog.ontouchend = event => {
  if (!touchStart) return;
  const end = event.changedTouches[0];
  const dx = end.clientX - touchStart.clientX;
  const dy = end.clientY - touchStart.clientY;
  touchStart = null;
  if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.4) {
    event.preventDefault();
    showSlide(current + (dx < 0 ? 1 : -1));
  }
};
