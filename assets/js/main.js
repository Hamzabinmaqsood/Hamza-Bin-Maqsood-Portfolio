// All essential content and links are present in the generated HTML.
(() => {
  'use strict';
  const $ = (selector, scope = document) => scope.querySelector(selector);
  const root = document.documentElement;
  const header = $('#header');
  const nav = $('#nav');
  const menu = $('#menu');
  const theme = $('#theme');
  const currentTheme = () => root.dataset.theme === 'dark';
  theme.setAttribute('aria-pressed', String(currentTheme()));
  theme.addEventListener('click', () => {
    root.dataset.theme = currentTheme() ? 'light' : 'dark';
    theme.setAttribute('aria-pressed', String(currentTheme()));
    try { localStorage.setItem('hm-theme', root.dataset.theme); } catch {}
  });

  function openMenu(value) {
    header.classList.toggle('expanded', value);
    menu.setAttribute('aria-expanded', String(value));
  }
  menu.addEventListener('click', () => {
    const show = !header.classList.contains('expanded');
    openMenu(show);
    if (show) $('a', nav).focus();
  });
  document.addEventListener('click', event => {
    if (!header.contains(event.target) || event.target.closest('a')) openMenu(false);
  });
  header.addEventListener('focusout', event => {
    if (event.relatedTarget && !header.contains(event.relatedTarget)) openMenu(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && header.classList.contains('expanded')) {
      openMenu(false);
      menu.focus();
    }
  });
  const links = Array.from(nav.querySelectorAll('a'));
  const sections = links.map(link => $(link.hash));
  function indicateSection() {
    let active = -1;
    sections.forEach((section, index) => {
      if (section.getBoundingClientRect().top <= header.offsetHeight + 80) active = index;
    });
    if (window.innerHeight + window.scrollY >= root.scrollHeight - 4) active = links.length - 1;
    links.forEach((link, index) => {
      if (index === active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }
  window.addEventListener('scroll', indicateSection, { passive: true });
  window.addEventListener('resize', () => { openMenu(false); indicateSection(); });

  const time = new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Asia/Karachi', hour: '2-digit', minute: '2-digit', hour12: false
  });
  const clock = () => { $('#time').textContent = time.format(new Date()) + ' PKT'; };
  clock();
  setInterval(clock, 30000);
  $('#year').textContent = String(new Date().getFullYear());

  function select(button) {
    button.parentElement.querySelectorAll('button').forEach(b =>
      b.setAttribute('aria-pressed', String(button === b)));
  }
  function bindFilter(group, selector, status) {
    const cards = Array.from(document.querySelectorAll(selector));
    $(group).addEventListener('click', event => {
      const button = event.target.closest('button');
      if (!button) return;
      select(button);
      const value = button.dataset.filter;
      let visible = 0;
      cards.forEach(card => {
        card.hidden = value !== 'all' && value !== card.dataset.category && value !== card.dataset.discipline;
        if (!card.hidden) visible += 1;
      });
      if (status) $(status).textContent = visible + (group === '#filters' ? ' project' : ' credential') + (visible === 1 ? '' : 's');
    });
  }
  bindFilter('#filters', '.project', '#count');
  bindFilter('#certFilters', '.credential', '#certCount');

  const dialog = $('#viewer');
  const preview = $('#preview');
  if (typeof dialog.showModal === 'function') {
    let origin;
    document.querySelectorAll('.project-notes').forEach(details => {
      const card = details.closest('.project');
      const stage = $('.stage', card);
      const summary = $('summary', details);
      summary.setAttribute('aria-haspopup', 'dialog');
      if (stage) {
        // The visible summary remains the keyboard entry point for this action.
        stage.classList.add('expandable');
        stage.addEventListener('click', () => summary.click());
      }
      summary.addEventListener('click', event => {
        event.preventDefault();
        $('#modalTitle').textContent = $('h3', details.closest('.project')).textContent;
        // Move the live sample to preserve input state, listeners and unique IDs.
        origin = details;
        preview.replaceChildren($('.notes', details));
        dialog.showModal();
        dialog.scrollTop = 0;
      });
    });
    dialog.addEventListener('close', () => {
      const notes = $('.notes', preview);
      if (origin && notes) {
        notes.querySelectorAll('video').forEach(video => video.pause());
        origin.append(notes);
      }
      origin = null;
      preview.replaceChildren();
    });
    dialog.addEventListener('click', event => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
    });
  }

  // The examples are local simulations. No requests are sent to project servers.
  const examples = {
    docs(panel) {
      panel.querySelectorAll('[data-question]').forEach(button => button.addEventListener('click', () => {
        select(button);
        const fees = button.dataset.question === 'shipping';
        $('.question', panel).textContent = fees ? 'Who pays for return shipping?' : 'Can I return an unused item on day 10?';
        $('.answer', panel).textContent = fees ? 'The policy doesn’t specify who pays.' : 'Yes. You have 14 days from delivery.';
        $('cite', panel).textContent = fees ? 'Section 2 covers timing only' : 'Returns policy · Section 2';
      }));
    },
    press(panel) {
      const button = $('button', panel);
      const headline = $('.story strong', panel);
      const before = headline.textContent;
      const after = $('.revision strong', panel).textContent;
      button.addEventListener('click', () => {
        const show = headline.textContent === before;
        headline.textContent = show ? after : before;
        button.textContent = show ? 'Reset preview' : 'Preview update';
      });
    },
    geo(panel) {
      const report = $('.report', panel);
      panel.querySelectorAll('[data-lang]').forEach(button => button.addEventListener('click', () => {
        select(button);
        const urdu = button.dataset.lang === 'ur';
        report.lang = button.dataset.lang;
        report.dir = urdu ? 'rtl' : 'ltr';
        $('.reading span', report).textContent = urdu ? 'نباتاتی اشاریہ' : 'Vegetation index';
        $('p', report).textContent = urdu ? 'چھ ہفتوں میں فصل کی صحت بہتر ہوئی۔' : 'Crop health improved over six weeks.';
      }));
    },
    leads(panel) {
      const input = $('input', panel);
      function update() {
        const min = Number(input.value);
        let count = 0;
        let total = 0;
        $('output', panel).textContent = min + '/10';
        panel.querySelectorAll('[data-score]').forEach(label => {
          const hot = Number(label.dataset.score) >= min;
          label.classList.toggle('hot', hot);
          label.textContent = hot ? 'Alert' : 'Log only';
          count += Number(hot);
          total++;
        });
        $('.footnote', panel).textContent = total + ' leads logged · ' + count + ' Discord alert' + (count === 1 ? '' : 's');
      }
      input.addEventListener('input', update);
      update();
    },
    travel(panel) {
      panel.querySelectorAll('[data-day]').forEach(button => button.addEventListener('click', () => {
        select(button);
        const first = button.dataset.day === '1';
        $('.route strong', panel).textContent = first ? 'Islamabad' : 'Murree';
        $('.route p', panel).textContent = first ? 'Faisal Mosque → Daman-e-Koh' : 'Mall Road → Kashmir Point';
      }));
    },
    students(panel) {
      const input = $('input', panel);
      const rows = Array.from(panel.querySelectorAll('tbody tr'));
      input.addEventListener('input', () => {
        const query = input.value.trim().toLowerCase();
        rows.forEach(row => {
          row.hidden = !Array.from(row.cells).some(cell => cell.textContent.toLowerCase().includes(query));
        });
        $('.no-result', panel).textContent = rows.some(row => !row.hidden) ? '' : 'No matching records';
      });
    }
  };
  document.querySelectorAll('[data-demo]').forEach(panel => examples[panel.dataset.demo]?.(panel));

  const copy = $('#copy');
  let reset;
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText($('#email').textContent.trim());
      copy.textContent = 'Copied ✓';
    } catch {
      const range = document.createRange();
      range.selectNodeContents($('#email'));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      copy.textContent = 'Email selected';
    }
    $('#copied').textContent = copy.textContent;
    clearTimeout(reset);
    reset = setTimeout(() => { copy.textContent = 'Copy email'; $('#copied').textContent = ''; }, 2500);
  });
  root.classList.add('enhanced');
  indicateSection();
})();
