// The document and verification links also work without JavaScript.
(() => {
  const dialog = document.querySelector('#viewer');
  if (typeof dialog.showModal !== 'function') return;
  const grid = document.querySelector('.cert-grid');
  grid.addEventListener('click', event => {
    const link = event.target.closest('.thumb');
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const item = link.closest('.credential');
    const title = item.querySelector('h3').textContent;
    const image = new Image();
    image.src = link.href;
    image.alt = title + ' certificate preview';
    document.querySelector('#modalTitle').textContent = title;
    document.querySelector('#preview').replaceChildren(image, item.querySelector('.row-links').cloneNode(true));
    dialog.showModal();
    dialog.scrollTop = 0;
  });
})();
