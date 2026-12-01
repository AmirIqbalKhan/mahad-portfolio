function setUpNavigation() {
  const header = document.querySelector('.site-header');
  const toggle = header.querySelector('.nav-toggle');
  const label = toggle.querySelector('.nav-toggle-label');
  const nav = document.getElementById('primary-nav');
  const current = nav.querySelector('[aria-current]');
  const currentType = current.getAttribute('aria-current');
  const contact = nav.querySelector('.contact-link');
  const phone = matchMedia('(max-width: 740px)');

  function setOpen(open) {
    header.classList.toggle('menu-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    label.textContent = open ? 'Close' : 'Menu';
    nav.inert = phone.matches && !open;
  }

  function syncLayout() {
    const focused = document.activeElement;
    toggle.hidden = !phone.matches;
    setOpen(false);
    if (phone.matches && nav.contains(focused)) toggle.focus({ preventScroll: true });
    if (!phone.matches && focused === toggle) nav.querySelector('[aria-current]').focus({ preventScroll: true });
  }

  function syncLocation() {
    const atContact = location.hash === '#contact';
    current.removeAttribute('aria-current');
    contact.removeAttribute('aria-current');
    (atContact ? contact : current).setAttribute('aria-current', atContact ? 'location' : currentType);
  }

  header.classList.add('nav-ready');
  toggle.addEventListener('click', () => setOpen(!header.classList.contains('menu-open')));
  header.addEventListener('keydown', event => {
    if (event.key === 'Escape' && header.classList.contains('menu-open')) {
      event.preventDefault();
      toggle.focus({ preventScroll: true });
      setOpen(false);
    }
  });
  document.addEventListener('pointerdown', event => {
    if (header.classList.contains('menu-open') && !header.contains(event.target)) setOpen(false);
  });
  document.addEventListener('focusin', event => {
    if (header.classList.contains('menu-open') && !header.contains(event.target)) setOpen(false);
  });
  nav.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || !phone.matches || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    setOpen(false);
    if (link.getAttribute('href').startsWith('#')) {
      document.getElementById(link.hash.slice(1))?.focus({ preventScroll: true });
    }
  });
  addEventListener('hashchange', () => { setOpen(false); syncLocation(); });
  addEventListener('pageshow', event => {
    if (event.persisted) { syncLocation(); syncLayout(); }
  });
  phone.addEventListener('change', syncLayout);
  syncLocation();
  syncLayout();
}

function setUpIndex() {
  const grid = document.querySelector('.project-grid');
  if (!grid) return;
  const filters = [...document.querySelectorAll('[data-filter]')];
  const cards = [...grid.querySelectorAll('.project-card')];
  const layouts = [document.getElementById('grid'), document.getElementById('list')];
  function remember(values) {
    if (location.protocol !== 'file:') history.replaceState({ ...history.state, ...values }, '');
  }
  function filter(category, save = true) {
    let count = 0;
    for (const card of cards) {
      card.hidden = category !== 'All' && card.dataset.category !== category;
      if (!card.hidden) count++;
    }
    for (const control of filters) control.setAttribute('aria-pressed', String(control.dataset.filter === category));
    document.getElementById('project-count').textContent = String(count).padStart(2, '0');
    document.getElementById('filter-status').textContent = count + (count === 1 ? ' project shown' : ' projects shown');
    if (save) remember({ category });
  }
  function layout(mode, save = true) {
    grid.classList.toggle('is-list', mode === 'list');
    for (const control of layouts) control.setAttribute('aria-pressed', String(control.id === mode));
    if (save) remember({ layout: mode });
  }
  for (const control of filters) control.addEventListener('click', () => filter(control.dataset.filter));
  for (const control of layouts) control.addEventListener('click', () => layout(control.id));
  filter(history.state?.category || 'All', false);
  layout(history.state?.layout || 'grid', false);
}

function setUpViewer() {
  const dialog = document.getElementById('viewer');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const links = [...document.querySelectorAll('[data-view]')];
  if (!links.length) return;
  const title = document.getElementById('viewer-title');
  const image = document.getElementById('viewer-image');
  const stage = dialog.querySelector('.viewer-stage');
  const zoomIn = document.getElementById('zoom-in');
  const zoomOut = document.getElementById('zoom-out');
  let index = 0;
  let zoom = 1;
  let opener;

  function sizeImage() {
    if (!dialog.open || !image.naturalWidth || !image.naturalHeight) return;
    const fit = Math.min(stage.clientWidth / image.naturalWidth, stage.clientHeight / image.naturalHeight);
    image.style.width = Math.max(1, Math.floor(image.naturalWidth * fit * zoom)) + 'px';
    image.style.height = Math.max(1, Math.floor(image.naturalHeight * fit * zoom)) + 'px';
    zoomOut.disabled = zoom <= 1;
    zoomIn.disabled = zoom >= 6;
  }
  function scale(next) {
    const cx = (stage.scrollLeft + stage.clientWidth / 2) / Math.max(1, stage.scrollWidth);
    const cy = (stage.scrollTop + stage.clientHeight / 2) / Math.max(1, stage.scrollHeight);
    zoom = Math.min(6, Math.max(1, next));
    sizeImage();
    stage.scrollLeft = cx * stage.scrollWidth - stage.clientWidth / 2;
    stage.scrollTop = cy * stage.scrollHeight - stage.clientHeight / 2;
  }
  function show(position) {
    index = (position + links.length) % links.length;
    const link = links[index];
    zoom = 1;
    title.textContent = link.dataset.title;
    image.alt = link.dataset.title;
    image.style.width = '0';
    image.style.height = '0';
    image.src = link.href;
    stage.scrollTo(0, 0);
    document.getElementById('viewer-count').textContent = (index + 1) + ' / ' + links.length;
    if (image.complete) sizeImage();
  }
  for (const [i, link] of links.entries()) {
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      opener = link;
      dialog.showModal();
      document.body.classList.add('viewing');
      show(i);
    });
  }
  image.addEventListener('load', sizeImage);
  new ResizeObserver(sizeImage).observe(stage);
  zoomOut.addEventListener('click', () => scale(zoom / 1.65));
  zoomIn.addEventListener('click', () => scale(zoom * 1.65));
  document.getElementById('fit-view').addEventListener('click', () => scale(1));
  document.getElementById('view-prev').addEventListener('click', () => show(index - 1));
  document.getElementById('view-next').addEventListener('click', () => show(index + 1));
  document.getElementById('viewer-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => {
    document.body.classList.remove('viewing');
    opener?.focus({ preventScroll: true });
  });
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  dialog.addEventListener('keydown', event => {
    if (event.key === '+' || event.key === '=') scale(zoom * 1.65);
    if (event.key === '-') scale(zoom / 1.65);
    if (zoom === 1 && (event.key === 'ArrowLeft' || event.key === 'ArrowRight')) {
      event.preventDefault();
      show(index + (event.key === 'ArrowLeft' ? -1 : 1));
    }
  });
}
setUpNavigation();
setUpIndex();
setUpViewer();
