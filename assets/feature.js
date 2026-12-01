// The exterior is the common image between the contact sheet and featured project.
function setUpContactSheet(story, slides, motion, onArrival) {
  const source = story.querySelector('.field-origin .tile-crop');
  const frame = story.querySelector('.story-frame');
  const target = frame.querySelector('.hero-picture');
  const traveler = new Image();
  traveler.alt = '';
  traveler.setAttribute('aria-hidden', 'true');
  traveler.className = 'travel-photo';
  traveler.hidden = true;
  traveler.sizes = '100vw';
  traveler.srcset = slides[0].srcset;
  traveler.src = slides[0].src;
  frame.append(traveler);

  let geometry;
  let raf = 0;
  let arrived;
  let lastProgress = -1;
  const clamp = value => Math.max(0, Math.min(1, value));
  const mix = (a, b, amount) => a + (b - a) * amount;

  function setArrived(value) {
    if (arrived === value) return;
    arrived = value;
    onArrival(value);
  }

  function paint() {
    raf = 0;
    if (motion.matches || !geometry || !traveler.naturalWidth) {
      story.classList.remove('is-tracking', 'in-transit');
      traveler.hidden = true;
      lastProgress = -1;
      setArrived(true);
      return;
    }
    const { from, to, start, end, imageHeight } = geometry;
    const p = clamp((window.scrollY - start) / (end - start));
    if (p === lastProgress) return;
    lastProgress = p;
    const flying = p > 0 && p < 1;
    story.classList.add('is-tracking');
    story.classList.toggle('in-transit', flying);
    traveler.hidden = !flying;
    const arrival = clamp((p - .85) / .15);
    story.style.setProperty('--arrival', arrival);
    story.style.setProperty('--travel', p);
    story.style.setProperty('--field-opacity', 1 - clamp(p / .65));
    if (flying) {
      const ease = p * p * (3 - 2 * p);
      const width = mix(from.width, to.width, ease);
      const height = mix(from.height, to.height, ease);
      // Reveal more of one undistorted image as the aperture changes shape.
      const scale = Math.max(width / to.width, height / imageHeight);
      const cropX = Math.max(0, (to.width - width / scale) / 2);
      const cropY = Math.max(0, (imageHeight - height / scale) / 2);
      const x = mix(from.left - to.left, 0, ease) - cropX * scale;
      const y = mix(from.top - to.top, 0, 1 - (1 - p) ** 2.3) - cropY * scale;
      traveler.style.transform = 'translate3d(' + x + 'px,' + y + 'px,0) scale(' + scale + ')';
      traveler.style.clipPath = 'inset(' + cropY + 'px ' + cropX + 'px)';
    }
    setArrived(p === 1);
  }

  function measure() {
    const from = source.getBoundingClientRect();
    const to = target.getBoundingClientRect();
    if (from.width && to.width && traveler.naturalWidth) {
      const start = Math.max(0, from.top + scrollY - innerHeight * .68);
      geometry = {
        from, to, start, end: Math.max(start + 1, to.top + scrollY - innerHeight * .08),
        imageHeight: to.width * traveler.naturalHeight / traveler.naturalWidth
      };
      traveler.style.width = to.width + 'px';
      traveler.style.height = geometry.imageHeight + 'px';
    }
    lastProgress = -1;
    paint();
  }

  function onScroll() {
    if (motion.matches || raf || (arrived && geometry && scrollY >= geometry.end)) return;
    raf = requestAnimationFrame(paint);
  }
  addEventListener('scroll', onScroll, { passive: true });
  addEventListener('resize', measure);
  addEventListener('pageshow', measure);
  motion.addEventListener('change', measure);
  traveler.addEventListener('load', measure);
  const observer = new ResizeObserver(measure);
  [source, target, story].forEach(element => observer.observe(element));
  document.fonts.ready.then(measure);
  measure();
}

function setUpPlates() {
  const feature = document.querySelector('[data-feature]');
  if (!feature) return;
  const slides = JSON.parse(document.getElementById('slide-data').textContent);
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const story = feature.closest('.motion-story');
  const frame = feature.querySelector('.story-frame');
  const plate = frame.querySelector('.plate');
  const picture = frame.querySelector('.hero-picture');
  const title = document.getElementById('slide-name');
  const caption = document.getElementById('slide-caption');
  const count = document.getElementById('slide-number');
  const status = document.getElementById('plate-status');
  const play = document.getElementById('play-plates');
  const chapters = feature.querySelector('.chapters');
  const tabs = [...chapters.querySelectorAll('button')];
  const drawings = feature.querySelectorAll('[data-drawing]');
  let playing = !motion.matches;
  let inView = false;
  let arrived = false;
  let hovered = false;
  let timer;
  let current = 0;
  let requested = 0;
  let version = 0;

  function schedule() {
    clearTimeout(timer);
    play.setAttribute('aria-label', playing ? 'Pause automatic views' : 'Play automatic views');
    play.toggleAttribute('data-paused', !playing);
    const cycling = playing && inView && arrived && !hovered && !document.hidden;
    plate.classList.toggle('cycling', cycling);
    if (cycling) {
      timer = setTimeout(() => select(requested + 1, false), 6500);
    }
  }

  function stop() {
    playing = false;
    schedule();
  }

  async function select(position, manual = true) {
    if (manual) stop();
    const next = (position + slides.length) % slides.length;
    const ticket = ++version;
    requested = next;
    if (next === current) {
      schedule();
      return;
    }
    const slide = slides[next];
    const img = new Image();
    img.alt = slide.alt;
    img.sizes = '100vw';
    img.srcset = slide.srcset;
    img.src = slide.src;
    try {
      await img.decode();
    } catch {
      if (ticket === version) {
        requested = current;
        status.textContent = 'This view could not load. Select it again to retry.';
        stop();
      }
      return;
    }
    if (ticket !== version) return;
    if (!manual && (!playing || !inView || !arrived || hovered || document.hidden)) {
      requested = current;
      schedule();
      return;
    }
    const direction = (next === (current + 1) % slides.length) ? 1 : -1;
    current = next;
    plate.classList.toggle('paper', slide.paper);
    picture.replaceChildren(img);
    picture.dataset.index = String(next);
    const previousTitle = title.textContent;
    title.textContent = slide.title;
    caption.textContent = slide.caption;
    count.textContent = String(next + 1).padStart(2, '0') + ' / 04';
    tabs.forEach((tab, i) => tab.setAttribute('aria-pressed', String(i === next)));
    for (const link of drawings) link.hidden = Number(link.dataset.drawing) !== next;
    if (manual) status.textContent = slide.title + '. ' + slide.caption;
    if (!motion.matches && img.animate) {
      const timing = { duration: 420, easing: 'cubic-bezier(.2,.72,.24,1)' };
      img.animate([{ opacity: .65 }, { opacity: 1 }], timing);
      const strip = title.parentElement;
      strip.querySelector('.exiting-title')?.remove();
      const exiting = title.cloneNode(false);
      exiting.removeAttribute('id');
      exiting.setAttribute('aria-hidden', 'true');
      exiting.className = 'exiting-title';
      exiting.textContent = previousTitle;
      strip.append(exiting);
      title.getAnimations().forEach(animation => animation.cancel());
      title.animate([
        { opacity: 0, transform: 'translateX(' + direction * 42 + '%)' },
        { opacity: 1, transform: 'translateX(0)' }
      ], { ...timing, duration: 580 });
      const exit = exiting.animate([
        { opacity: 1, transform: 'translateX(0)' },
        { opacity: 0, transform: 'translateX(' + direction * -52 + '%)' }
      ], { ...timing, duration: 320, fill: 'forwards' });
      exit.onfinish = () => exiting.remove();
      caption.getAnimations().forEach(animation => animation.cancel());
      caption.animate([{ opacity: 0 }, { opacity: 1 }], timing);
    }
    schedule();
  }

  tabs.forEach((button, index) => button.addEventListener('click', () => select(index)));
  for (const study of story.querySelectorAll('[data-study]')) {
    const index = slides.findIndex(slide => slide.key === study.dataset.study);
    study.href = '#featured';
    study.addEventListener('click', event => {
      if (event.button || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      select(index);
      // Leave the browser's hash navigation and Back behavior intact.
      tabs[index].focus({ preventScroll: true });
    });
  }
  chapters.addEventListener('keydown', event => {
    const index = tabs.indexOf(event.target);
    const positions = { ArrowLeft: index - 1, ArrowRight: index + 1, Home: 0, End: tabs.length - 1 };
    if (index < 0 || !(event.key in positions)) return;
    event.preventDefault();
    const next = (positions[event.key] + tabs.length) % tabs.length;
    tabs[next].focus();
    select(next);
  });
  document.getElementById('slide-prev').addEventListener('click', () => select(requested - 1));
  document.getElementById('slide-next').addEventListener('click', () => select(requested + 1));
  play.addEventListener('click', () => {
    playing = !playing;
    hovered = false;
    schedule();
  });
  feature.addEventListener('focusin', event => {
    if (!arrived && event.target.closest('.plate')) frame.scrollIntoView({ block: 'start' });
    if (event.target !== play) stop();
  });
  for (const region of feature.querySelectorAll('.plate-notes, .transport, .feature-foot')) {
    region.addEventListener('pointerenter', event => {
      hovered = event.pointerType === 'mouse';
      schedule();
    });
    region.addEventListener('pointerleave', () => { hovered = false; schedule(); });
  }
  document.addEventListener('visibilitychange', schedule);
  motion.addEventListener('change', () => {
    if (!motion.matches) return;
    stop();
    frame.getAnimations?.({ subtree: true }).forEach(animation => animation.cancel());
    frame.querySelector('.exiting-title')?.remove();
  });
  const visibility = new IntersectionObserver(([entry]) => {
    inView = entry.isIntersecting && entry.intersectionRatio >= .55;
    schedule();
  }, { threshold: [0, .55] });
  visibility.observe(frame);
  [chapters, feature.querySelector('.slide-controls'), play.parentElement].forEach(el => { el.hidden = false; });
  setUpContactSheet(story, slides, motion, value => {
    arrived = value;
    plate.classList.toggle('at-rest', value);
    schedule();
  });
  schedule();
}

setUpPlates();
