/* Lightweight portfolio renderer. Content lives in /content/*.json for Pages CMS. */
(() => {
  'use strict';
  const $ = (selector, parent = document) => parent.querySelector(selector);
  const $$ = (selector, parent = document) => [...parent.querySelectorAll(selector)];
  const escapeHTML = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const safeURL = (value) => {
    if (typeof value !== 'string') return '';
    const v = value.trim();
    // Only public https links for projects.
    return /^https:\/\/[^\s]+$/i.test(v) ? v : '';
  };
  const safeAssetPath = (value) => {
    if (typeof value !== 'string') return '';
    const v = value.trim();
    return /^assets\/images\/[a-zA-Z0-9_./-]+\.(png|jpg|jpeg|webp)$/i.test(v) ? v : '';
  };
  const visibleItems = (items) => (Array.isArray(items) ? items : []).filter(x => x && x.visible !== false).sort((a,b) => (Number(a.order) || 999) - (Number(b.order) || 999));
  const stat = (id, count) => { const el = $(id); if (el) el.textContent = String(count).padStart(2,'0'); };

  const navToggle = $('#navToggle');
  const navMenu = $('#navMenu');
  const closeMenu = () => { navMenu.classList.remove('open'); navToggle.setAttribute('aria-expanded','false'); navToggle.setAttribute('aria-label','Open menu'); };
  navToggle?.addEventListener('click', () => {
    const open = navMenu.classList.toggle('open');
    navToggle.setAttribute('aria-expanded',String(open));
    navToggle.setAttribute('aria-label',open ? 'Close menu' : 'Open menu');
  });
  $$('#navMenu a').forEach(a => a.addEventListener('click',closeMenu));
  document.addEventListener('keydown',e => { if(e.key==='Escape') closeMenu(); });
  document.addEventListener('click',e => { if(navMenu.classList.contains('open') && !e.target.closest('.nav')) closeMenu(); });
  const themeToggle = $('#themeToggle');
  try { if(localStorage.getItem('hbm-theme')==='light') document.documentElement.dataset.theme='light'; } catch(e) {}
  function refreshThemeButton() { const light = document.documentElement.dataset.theme === 'light'; themeToggle?.setAttribute('aria-label',`Switch to ${light ? 'dark' : 'light'} theme`); }
  refreshThemeButton();
  themeToggle?.addEventListener('click', () => {
    const next = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
    document.documentElement.dataset.theme=next;
    try { localStorage.setItem('hbm-theme',next); } catch(e) {}
    refreshThemeButton();
  });
  $('#year').textContent = new Date().getFullYear();
  const progress = $('#readingProgress');
  const onScroll = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    if(progress) progress.style.width = `${max > 0 ? (scrollY/max)*100 : 0}%`;
  };
  window.addEventListener('scroll',onScroll,{passive:true}); onScroll();
  if('IntersectionObserver' in window){
    const observer = new IntersectionObserver(entries => {
      entries.forEach(e => { if(e.isIntersecting){ $$('#navMenu a').forEach(a=>a.classList.toggle('active',a.hash==='#'+e.target.id)); }});
    },{rootMargin:'-20% 0px -65% 0px'});
    $$('main section[id]').forEach(el=>observer.observe(el));
  }

  const load = async (path) => {
    const response = await fetch(path, { cache:'no-cache' });
    if(!response.ok) throw new Error(`Failed to load ${path}: ${response.status}`);
    return response.json();
  };
  const renderSkills = (items) => {
    $('#skillsGrid').innerHTML = items.map((s,i) => `<article class="skill-card"><span class="skill-num">AREA ${String(i+1).padStart(2,'0')}</span><h3>${escapeHTML(s.title)}</h3><ul class="skill-list">${(Array.isArray(s.items)?s.items:[]).map(x=>`<li>${escapeHTML(x)}</li>`).join('')}</ul></article>`).join('') || '<p class="empty-state">Skills coming soon.</p>';
  };
  const renderExperience = (items) => {
    $('#experienceTimeline').innerHTML = items.map(x=>`<article class="timeline-item"><div class="timeline-date">${escapeHTML(x.date)}</div><div><div class="timeline-role"><h3>${escapeHTML(x.role)}</h3><span class="timeline-company">${escapeHTML(x.company)}</span></div><ul class="timeline-points">${(Array.isArray(x.points)?x.points:[]).map(p=>`<li>${escapeHTML(p)}</li>`).join('')}</ul><div class="timeline-tags">${(Array.isArray(x.tags)?x.tags:[]).map(t=>`<span class="tag">${escapeHTML(t)}</span>`).join('')}</div></div></article>`).join('') || '<p class="empty-state">Experience coming soon.</p>';
  };
  const projectMarkup = (project, index) => {
    const github = safeURL(project.github);
    const live = safeURL(project.live);
    const shot = safeAssetPath(project.screenshot);
    const secondaryShot = safeAssetPath(project.secondaryScreenshot);
    const architecture = typeof project.architecture === 'string' ? project.architecture.trim() : '';
    const hasTest = Boolean(live || project.testPayload || project.testEndpoint || secondaryShot);

    return `<article class="project-card">
      ${shot ? `<div class="project-media"><img src="${escapeHTML(shot)}" alt="${escapeHTML(project.title)} preview" loading="lazy" /></div>` : ''}
      <div class="project-card-top">
        <span class="project-card-index">PROJECT / ${String(index + 1).padStart(2, '0')}</span>
        <span class="project-cat">${escapeHTML(project.category || 'Project')}</span>
      </div>
      <h3>${escapeHTML(project.title)}</h3>
      <p>${escapeHTML(project.description)}</p>
      ${architecture ? `<p class="project-arch"><strong>Pipeline:</strong> <code>${escapeHTML(architecture)}</code></p>` : ''}
      <ul class="project-points">${(Array.isArray(project.points) ? project.points : []).slice(0, 3).map(p => `<li>${escapeHTML(p)}</li>`).join('')}</ul>
      <div class="project-tags">${(Array.isArray(project.tags) ? project.tags : []).map(t => `<span>${escapeHTML(t)}</span>`).join('')}</div>
      <div class="project-links">
        ${github ? `<a href="${escapeHTML(github)}" target="_blank" rel="noopener noreferrer">Source code ↗</a>` : ''}
        ${live ? `<a href="${escapeHTML(live)}" target="_blank" rel="noopener noreferrer">Live demo ↗</a>` : ''}
        ${hasTest ? `<button type="button" class="project-try-btn" data-project-index="${index}">${secondaryShot && !live && !project.testPayload && !project.testEndpoint ? 'Output preview ↗' : 'Test / Try ↗'}</button>` : ''}
        ${!github && !live && !hasTest ? '<span class="muted-link">Project details available on request</span>' : ''}
      </div>
    </article>`;
  };
  const renderProjects = (items) => {
    const categories = ['All',...new Set(items.map(p=>p.category).filter(Boolean))];
    let active = 'All';
    const bar = $('#projectFilters');
    const grid = $('#projectsGrid');
    const redraw = () => {
      $$('.filter-btn',bar).forEach(b => b.setAttribute('aria-pressed',String(b.dataset.category===active)));
      const filtered = active==='All' ? items : items.filter(p=>p.category===active);
      // Pass original index so data-project-index maps to `items` directly.
      grid.innerHTML = filtered.map((p) => projectMarkup(p, items.indexOf(p))).join('') || '<p class="empty-state">No projects in this category yet.</p>';
    };
    bar.innerHTML = categories.map(cat=>`<button type="button" class="filter-btn" data-category="${escapeHTML(cat)}" aria-pressed="${cat==='All'}">${escapeHTML(cat)}${cat==='All' ? ` <span>(${items.length})</span>` : ''}</button>`).join('');
    bar.addEventListener('click',e=>{const btn=e.target.closest('button[data-category]');if(!btn)return;active=btn.dataset.category;redraw();});
    redraw();
    attachProjectModal(items, grid);
  };

  const attachProjectModal = (projects, grid) => {
    let modal = $('#projectModal');
    if (!modal) {
      modal = document.createElement('div');
      modal.id = 'projectModal';
      modal.className = 'project-modal';
      modal.setAttribute('role', 'dialog');
      modal.setAttribute('aria-modal', 'true');
      modal.setAttribute('aria-hidden', 'true');
      modal.hidden = true;
      modal.innerHTML = `
        <div class="project-modal-backdrop" data-close-modal></div>
        <div class="project-modal-dialog" tabindex="-1">
          <div class="project-modal-header">
            <h3 id="projectModalTitle"></h3>
            <button type="button" class="project-modal-close" data-close-modal aria-label="Close modal">✕</button>
          </div>
          <div id="projectModalBody" class="project-modal-body"></div>
        </div>`;
      document.body.appendChild(modal);
    }

    let lastFocused = null;
    const titleEl = $('#projectModalTitle', modal);
    const bodyEl = $('#projectModalBody', modal);

    const closeModal = () => {
      if (modal.hidden) return;
      modal.hidden = true;
      modal.setAttribute('aria-hidden', 'true');
      document.body.classList.remove('modal-open');
      bodyEl.innerHTML = '';
      lastFocused?.focus();
      lastFocused = null;
    };

    const openModal = (project, triggerEl) => {
      lastFocused = triggerEl || document.activeElement;
      titleEl.textContent = project.title || 'Project Preview';

      const live = safeURL(project.live);
      const github = safeURL(project.github);
      const secondaryShot = safeAssetPath(project.secondaryScreenshot);
      const architecture = typeof project.architecture === 'string' ? project.architecture.trim() : '';
      const endpoint = typeof project.testEndpoint === 'string' && project.testEndpoint.trim()
        ? project.testEndpoint.trim()
        : '';
      const payload = project.testPayload && typeof project.testPayload === 'object'
        ? JSON.stringify(project.testPayload, null, 2)
        : '';

      const parts = [];
      if (project.description) {
        parts.push(`<p>${escapeHTML(project.description)}</p>`);
      }
      if (architecture) {
        parts.push(`<div><strong>Architecture:</strong> <code>${escapeHTML(architecture)}</code></div>`);
      }
      if (secondaryShot) {
        parts.push(`<div><strong>Verified Output Preview:</strong><img src="${escapeHTML(secondaryShot)}" alt="${escapeHTML(project.title)} output preview" loading="lazy" style="margin-top:0.5rem;width:100%;border-radius:8px;display:block;" /></div>`);
      }
      if (endpoint) {
        parts.push(`<div><strong>Test Endpoint:</strong> <code>${escapeHTML(endpoint)}</code></div>`);
      }
      if (payload) {
        parts.push(`<div><strong>Sample Payload:</strong><pre><code>${escapeHTML(payload)}</code></pre></div>`);
      }
      if (live) {
        parts.push(`<p><a href="${escapeHTML(live)}" target="_blank" rel="noopener noreferrer">Open Live Demo ↗</a></p>`);
      } else if (github) {
        parts.push(`<p><a href="${escapeHTML(github)}" target="_blank" rel="noopener noreferrer">View Repository on GitHub ↗</a></p>`);
      }

      bodyEl.innerHTML = parts.join('') || '<p>No interactive test details configured for this project.</p>';
      modal.hidden = false;
      modal.setAttribute('aria-hidden', 'false');
      document.body.classList.add('modal-open');
      $('.project-modal-close', modal)?.focus();
    };

    if (!grid.dataset.modalBound) {
      grid.dataset.modalBound = '1';
      grid.addEventListener('click', (e) => {
        const btn = e.target.closest('.project-try-btn');
        if (!btn) return;
        const idx = Number(btn.dataset.projectIndex);
        const project = projects[idx];
        if (project) openModal(project, btn);
      });
    }

    if (!modal.dataset.bound) {
      modal.dataset.bound = '1';
      modal.addEventListener('click', (e) => {
        if (e.target.closest('[data-close-modal]')) closeModal();
      });
      document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !modal.hidden) closeModal();
      });
    }
  };

  async function init() {
    const requests = await Promise.allSettled([
      load('content/skills.json'), load('content/experience.json'), load('content/projects.json'), load('content/site.json')
    ]);
    const grids = ['#skillsGrid','#experienceTimeline','#projectsGrid'];
    requests.forEach((result,i)=>{if(result.status==='rejected'){if(!$(grids[i]).children.length)$(grids[i]).innerHTML='<p class="empty-state">Content could not load. Please refresh or try the live website.</p>'; console.warn(result.reason);}});
    if(requests[0].status==='fulfilled') renderSkills(visibleItems(requests[0].value));
    if(requests[1].status==='fulfilled') {const items=visibleItems(requests[1].value);renderExperience(items);stat('#statExperience',items.length);}
    if(requests[2].status==='fulfilled') {const items=visibleItems(requests[2].value);renderProjects(items);stat('#statProjects',items.length);}
    if(requests[3].status==='fulfilled') {
      const site=requests[3].value;
      for(const [key,id] of Object.entries({heroIntro:'.hero-intro',heroOpening:'#heroOpening',heroAccent:'#heroAccent',heroClosing:'#heroClosing',heroDescription:'#heroDescription',aboutParagraph1:'#aboutP1',aboutParagraph2:'#aboutP2',location:'#aboutLocation',contactDescription:'#contactDescription'})) {
        if(typeof site[key]==='string' && $(id)) $(id).textContent=site[key];
      }
      if(typeof site.email==='string' && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(site.email)) {
        $('#contactEmailLink').href=`mailto:${site.email}`;
      }

      // WhatsApp contact buttons. The number is editable in Pages CMS.
      // The fallback is this portfolio owner's number until they save the CMS field.
      const whatsappNumber=String(site.whatsapp || '+923473144690').replace(/\D/g,'');
      if(/^\d{10,15}$/.test(whatsappNumber)) {
        const message=encodeURIComponent('Hello Hamza, I visited your portfolio and would like to connect.');
        const whatsappURL=`https://wa.me/${whatsappNumber}?text=${message}`;
        for(const link of [$('.nav-contact'),$('#contactEmailAction')]) {
          if(!link) continue;
          link.href=whatsappURL;
          link.target='_blank';
          link.rel='noopener noreferrer';
        }
        const action=$('#contactEmailAction');
        if(action) action.innerHTML='Chat on WhatsApp <span aria-hidden="true">↗</span>';
        const links=$('.contact-links');
        if(links && !$('#contactWhatsAppLink')) {
          const whatsappLink=document.createElement('a');
          whatsappLink.id='contactWhatsAppLink';
          whatsappLink.textContent='WhatsApp ↗';
          whatsappLink.href=whatsappURL;
          whatsappLink.target='_blank';
          whatsappLink.rel='noopener noreferrer';
          links.prepend(whatsappLink);
        }
      }
    }
  }
  init();
})();
