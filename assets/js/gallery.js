// Native horizontal scrolling also works without JavaScript.
(() => {
  'use strict';
  const strip = document.querySelector('.film');
  if (!strip) return;
  const links = Array.from(strip.querySelectorAll('.enlarge'));
  const picks = Array.from(document.querySelectorAll('.pick'));
  const lightbox = document.querySelector('#lightbox');
  const canvas = lightbox.querySelector('.light-canvas');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const counter = document.querySelectorAll('.counter');
  const total = links.length;
  let index = 0;
  let scrollTimer;
  let pointerX = null;

  function paint(i) {
    index = i;
    links.forEach((link, k) => {
      link.tabIndex = k === i ? 0 : -1;
      link.closest('.slide').setAttribute('aria-hidden', String(k !== i));
    });
    picks.forEach((b,k) => b.setAttribute('aria-pressed', String(k === i)));
    counter.forEach(el => el.textContent = (i + 1) + ' / ' + total);
    if (!lightbox.open) return;
    const img = links[i].querySelector('img').cloneNode();
    canvas.replaceChildren(img);
    lightbox.querySelector('.light-label').textContent = img.alt;
    lightbox.querySelector('#original').href = links[i].href;
  }

  function jump(next, instant = false) {
    const i = (next + total) % total;
    clearTimeout(scrollTimer);
    paint(i);
    strip.scrollTo({left:i * strip.clientWidth,
      behavior:instant || reduced.matches || lightbox.open ? 'instant' : 'smooth'});
  }
  paint(index);
  // Wait for a swipe to settle. Intermediate frames of a smooth scroll
  // must not undo a selection or announce the wrong slide to screen readers.
  function syncSelection() {
    if (lightbox.open || !strip.clientWidth) return;
    const i = Math.max(0, Math.min(total-1, Math.round(strip.scrollLeft / strip.clientWidth)));
    if (i !== index) paint(i);
  }
  if ('onscrollend' in strip) {
    strip.addEventListener('scrollend', syncSelection);
  } else {
    strip.addEventListener('scroll', () => {
      clearTimeout(scrollTimer);
      scrollTimer = setTimeout(syncSelection, 120);
    }, {passive:true});
  }
  picks.forEach((btn,i) => btn.addEventListener('click', () => jump(i)));
  for (const button of document.querySelectorAll('.earlier, .later')) {
    button.hidden = total === 1;
    button.addEventListener('click', () => jump(index + (button.classList.contains('earlier') ? -1 : 1)));
  }
  function move(event) {
    if (event.metaKey || event.altKey || event.ctrlKey || event.shiftKey) return;
    if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft') return;
    event.preventDefault();
    jump(index + (event.key === 'ArrowRight' ? 1 : -1));
    if (event.target.matches('.enlarge')) links[index].focus({preventScroll:true});
  }
  document.querySelector('.showcase').addEventListener('keydown', move);
  lightbox.addEventListener('keydown', move);
  window.addEventListener('resize', () => jump(index,true));
  if (typeof lightbox.showModal !== 'function') return;
  links.forEach((link,i) => {
    link.setAttribute('aria-haspopup','dialog');
    link.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      lightbox.showModal();
      jump(i,true);
      lightbox.querySelector('button').focus();
    });
  });
  lightbox.querySelector('.light-top button').addEventListener('click', () => lightbox.close());
  lightbox.addEventListener('click', event => {
    if (event.target === lightbox) lightbox.close();
  });
  lightbox.addEventListener('close', () => {
    canvas.replaceChildren();
    jump(index,true);
    links[index].focus({preventScroll:true});
  });
  canvas.addEventListener('touchstart', event => {
    pointerX = event.touches.length === 1 ? event.touches[0].clientX : null;
  }, {passive:true});
  canvas.addEventListener('touchend', event => {
    if (pointerX === null || event.touches.length) return;
    const delta = event.changedTouches[0].clientX - pointerX;
    pointerX = null;
    if (Math.abs(delta) > 48) jump(index + (delta < 0 ? 1 : -1));
  }, {passive:true});
})();
