"""Publish CMS content as static HTML. Run from any directory before deploying."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
HOME = 'https://hamzabinmaqsood.github.io/Hamza-Bin-Maqsood-Portfolio/'
SOCIAL = ['https://github.com/Hamzabinmaqsood', 'https://www.linkedin.com/in/hamza-bin-maqsood-42336425b']
EXAMPLES = {'docs', 'press', 'leads', 'students', 'geo', 'travel'}


def e(s):
    return escape(str(s or ''), quote=True)


def read(key):
    return json.loads((ROOT / 'content' / f'{key}.json').read_text(encoding='utf8'))


def items(key):
    return sorted((x for x in read(key) if x.get('visible', True)),
                  key=lambda x: int(x.get('order') or 999))


def safe(raw):
    if not raw or not isinstance(raw, str):
        return ''
    if (re.fullmatch(r'assets/(?:images|docs|videos)/[a-zA-Z0-9/._-]+', raw)
            and '..' not in raw):
        return e(raw)
    if re.fullmatch(r'https://[^\s\\]+', raw) and urlsplit(raw).hostname:
        return e(raw)
    return ''


def icon(name='out'):
    return f'<svg aria-hidden="true"><use href="#{name}"/></svg>'


def link(url, title, context=""):
    if not safe(url):
        return ''
    label = f' aria-label="{e(title)} for {e(context)}"' if context else ''
    return f'<a href="{safe(url)}"{label} target="_blank" rel="noopener noreferrer">{e(title)} {icon()}</a>'


def tags(row):
    return '<ul class="tags">' + ''.join(f'<li>{e(t)}</li>' for t in row.get('tags', [])) + '</ul>'


def filters(data, labels):
    keys = list(dict.fromkeys(x.get('category') or 'Other' for x in data))
    options = [('all', 'All')] + [(x, labels.get(x, x)) for x in keys]
    return '\n'.join(f'<button data-filter="{e(k)}" aria-pressed="{str(k=="all").lower()}">{e(v)}</button>'
                     for k, v in options)


def project_filters(data):
    labels = ['all', 'AI engineering', 'SyntecX', 'Freelance', 'Personal', 'Volunteer', 'Full-stack']
    all_keys = [k for p in data for k in (p.get('category'), p.get('discipline')) if k]
    labels.extend(k for k in dict.fromkeys(all_keys) if k not in labels and k != 'Backend')
    return '\n'.join(
        f'<button type="button" data-filter="{e(k)}" aria-pressed="{str(k=="all").lower()}">'
        f'{e({"all":"All work", "AI engineering":"AI"}.get(k,k))}'
        f'<span>{len(data) if k=="all" else all_keys.count(k)}</span></button>'
        for k in labels if k == 'all' or k in all_keys)


def project(x, n):
    title = e(x['title'])
    cat = e(x.get('category') or 'Other')
    discipline = e(x.get('discipline'))
    style = e(x.get('style') or 'screen')
    key = x.get('example')
    demo = ''
    if key in EXAMPLES:
        demo = (ROOT / 'tools' / 'examples' / f'{key}.html').read_text(encoding='utf8')
    gallery = [(safe(g.get('image')), e(g.get('caption') or x['title']))
               for g in x.get('gallery', []) if safe(g.get('image'))]
    surface = ''
    if gallery:
        shots = ''.join(f'<img src="{url}" alt="{caption}" loading="lazy" decoding="async">'
                        for url, caption in gallery[:3 if style == 'mobile' else 1])
        if style == 'field':
            shots = '<div class="crop-label"><small>Field reports</small><span lang="ur" dir="rtl">فصل کی صحت</span><strong>Crop health</strong></div>' + shots
        elif style == 'chart':
            shots = '<div class="metric"><strong>746</strong><small>API processes</small></div>' + shots
        elif style == 'support':
            shots += '<div class="upgrade"><span>Angular 8</span> → <b>Angular 22</b></div>'
        surface = f'<div class="stage scene-{style}"><div class="device">{shots}</div></div>'
    elif style == 'olu':
        surface = ('<div class="stage scene-olu" aria-hidden="true"><div>Olu<br><em>Olufote.</em>'
                   '<small>The Wealth Pyramid</small></div><div class="pyramid"><i></i><i></i><i></i><i></i></div></div>')
    elif style == 'green':
        surface = ('<div class="stage scene-green"><div class="land"><img src="assets/images/logos/leaf.svg" alt="">'
                   '<strong>Green Pakistan 360</strong><small>Save The Trees</small></div></div>')
    elif demo:
        surface, demo = demo, ''
    details = ''.join(f'<p>{e(point)}</p>' for point in x.get('points', []))
    if x.get('architecture'):
        details += f'<p class="flow">{e(x["architecture"])}</p>'
    if safe(x.get('video')):
        details += f'<video controls preload="none" playsinline aria-label="{title} walkthrough" src="{safe(x["video"])}"></video>'
    if demo:
        details += '<h4>Interactive example</h4>' + demo
    if gallery:
        details += f'<div class="gallery gallery-{style}">'
        for url, caption in gallery:
            details += (f'<figure><a href="{url}" target="_blank" rel="noopener noreferrer">'
                        f'<img loading="lazy" src="{url}" alt="{caption}">'
                        f'<figcaption>{caption} {icon()}</figcaption></a></figure>')
        if style == 'support':
            details += ('<div class="change"><b>Angular 22</b><p>A shared header now shows the app count and a refresh control above the launcher.</p></div>')
        details += '</div>' 
    dest = 'Open portal' if x.get('access') else 'Visit website'
    links = link(x.get('live'), dest, x['title']) + link(x.get('github'), 'Source code', x['title'])
    more = ''
    if details:
        more = f"""<details class="project-notes"><summary aria-label="Case study for {title}">Case study {icon('plus')}</summary>
          <div class="notes">{details}<div class="row-links">{links}</div></div>
        </details>"""
    access = f'<small class="access">{icon("lock")} Account access</small>' if x.get('access') else ''
    label = cat + (f' · {discipline}' if discipline else '')
    return f"""<article aria-label="{title}" class="project" data-category="{cat}" data-discipline="{discipline}">
      {surface}
      <div class="project-copy">
        <div class="meta"><span>{label}</span>{access}</div>
        <h3>{title}</h3>
        <p>{e(x.get('description'))}</p>
        {tags(x)}
        <div class="row-links">{more}{links}</div>
      </div>
    </article>"""


def role(x):
    points = ''.join(f'<li>{e(t)}</li>' for t in x.get('points', []))
    proof = link(x.get('proof'), 'Related project')
    logo = safe(x.get('logo'))
    badge = f'<img src="{logo}" width="54" height="54" alt="" loading="lazy">' if logo else ''
    return f"""<article class="job">
      <div class="job-head">{badge}<div><p class="meta">{e(x.get('date'))}</p>
        <h3>{e(x.get('role'))}</h3><strong>{e(x.get('company'))}</strong></div></div>
      <ul class="points">{points}</ul>{tags(x)}
      {f'<div class="row-links">{proof}</div>' if proof else ''}
    </article>"""



def credential(x):
    title = e(x['title'])
    image = safe(x.get('image'))
    award = f'<span class="award">★ {e(x["award"])}</span>' if x.get('award') else ''
    thumbnail = ''
    if image:
        thumbnail = f'<a class="thumb" aria-label="Preview {title}" href="{image}"><img width="128" height="90" alt="" loading="lazy" src="{image}"></a>'
    actions = link(x.get('file'), 'Document', x['title']) + link(x.get('verificationUrl'), 'Verify', x['title'])
    return f"""<article class="credential" data-category="{e(x.get('category') or 'Other')}">
      {thumbnail}<div><div class="meta">{e(x.get('issuer'))} {award}</div>
      <h3>{title}</h3><p>{e(x.get('dateText'))}</p>
      <div class="row-links">{actions}</div></div>
    </article>"""


def metadata(site):
    title, desc = site['seoTitle'], site['seoDescription']
    person = {'@context': 'https://schema.org', '@type': 'Person', '@id': HOME+'#person',
              'name': 'Hamza Bin Maqsood', 'url': HOME,
              'image': HOME+'assets/images/hamza-profile.webp',
              'jobTitle': 'AI Engineer & Full-Stack Developer', 'description': desc,
              'knowsAbout': ['PHP', 'Python', 'React', 'Angular', 'FastAPI', 'Django', 'RAG', 'n8n'],
              'sameAs': SOCIAL}
    schema = json.dumps(person, ensure_ascii=False).replace('<', r'\u003c')
    return f"""<title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <script type="application/ld+json">{schema}</script>"""


def contact(site):
    mail = site['email'].strip()
    if not re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', mail):
        raise ValueError('Invalid contact email')
    html = f'<a class="pill" id="email" href="mailto:{e(mail)}">{e(mail)} {icon()}</a>'
    html += '<button class="copy js" id="copy">Copy email</button><span class="sr-only" role="status" id="copied"></span>'
    number = re.sub(r'\D', '', str(site.get('whatsapp') or ''))
    if 10 <= len(number) <= 15:
        html += f'<a class="social" href="https://wa.me/{number}">WhatsApp {icon()}</a>'
    return html


def build():
    site = read('site')
    projects, certs = items('projects'), items('certificates')
    html = INDEX.read_text(encoding='utf8')
    groups = {
        'METADATA': metadata(site),
        'PROJECTS': '\n'.join(project(x, i) for i, x in enumerate(projects, 1)),
        'FILTERS': project_filters(projects),
        'CERTIFICATES': '\n'.join(credential(x) for x in certs),
        'CERTFILTERS': filters(certs, {'training': 'Training', 'internship': 'Internships'}),
        'EXPERIENCE': '\n'.join(role(x) for x in items('experience')),
        'SKILLS': '\n'.join(f'<div><dt>{e(x["title"])}</dt><dd>{e(" · ".join(x.get("items", [])))}</dd></div>'
                            for x in items('skills')),
        'CONTACT': contact(site)
    }
    for key, markup in groups.items():
        pattern = fr'(<!-- STATIC_{key}_START -->).*?(<!-- STATIC_{key}_END -->)'
        html, found = re.subn(pattern, lambda m: m[1]+'\n'+markup+'\n'+m[2], html, flags=re.S)
        if found != 1:
            raise ValueError('Missing or duplicate markers for ' + key)
    slots = {'aboutParagraph1': 'aboutP1', 'aboutParagraph2': 'aboutP2', 'location': 'aboutLocation'}
    for field in ('heroIntro', 'heroOpening', 'heroAccent', 'heroClosing', 'heroDescription', 'contactDescription'):
        slots[field] = field
    for key, target in slots.items():
        pattern = fr'(<(span|em|p)\b[^>]*\bid="{target}"[^>]*>).*?(</\2>)'
        html, found = re.subn(pattern, lambda m: m[1]+e(site[key])+m[3], html, flags=re.S)
        if found != 1:
            raise ValueError('Missing profile slot ' + key)
    INDEX.write_text(html, encoding='utf8')
    print(f'Built {len(projects)} projects and {len(certs)} credentials.')


if __name__ == '__main__':
    build()
