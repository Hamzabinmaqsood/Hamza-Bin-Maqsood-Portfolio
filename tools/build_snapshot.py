"""Publish CMS content as static HTML. Run from any directory before deploying."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
HOME = 'https://hamzabinmaqsood.github.io/'
LEGACY = 'Hamza-Bin-Maqsood-Portfolio'
AUTHOR = 'Hamza Bin Maqsood'
CARD = HOME + 'assets/images/portfolio-card.jpg'
SOCIAL = ['https://github.com/Hamzabinmaqsood', 'https://www.linkedin.com/in/hamza-bin-maqsood-42336425b',
          'https://www.fiverr.com/emamaa']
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


def tags(row, *, limit=None):
    return '<ul class="tags">' + ''.join(f'<li>{e(t)}</li>' for t in row.get('tags', [])[:limit]) + '</ul>'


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


def slug(row):
    key = row.get('slug') or re.sub('[^a-z0-9]+', '-', row['title'].lower()).strip('-')
    if not re.fullmatch('[a-z0-9]+(-[a-z0-9]+)*', key):
        raise ValueError('Invalid project slug for ' + row['title'])
    return key


def images(row):
    return [(safe(g.get('image')), e(g.get('caption') or row['title']))
            for g in row.get('gallery', []) if safe(g.get('image'))]


def short_title(row):
    return row.get('shortTitle') or row['title']


def live_link(row, *, card=False):
    url = safe(row.get('live'))
    if not url or not url.startswith('https://'):
        return ''
    portal = row.get('access')
    default = ('Live portal' if portal else 'Live site') if card else ('Open portal' if portal else 'Visit website')
    label = row.get('liveLabel') or default
    action = link(row['live'], label, short_title(row) if card else '')
    return action.replace('<a ', '<a class="live-link" ', 1) if card else action


def project(x, n):
    title = e(short_title(x))
    cat = e(x.get('category') or 'Other')
    discipline = e(x.get('discipline'))
    style = e(x.get('style') or 'screen')
    gallery = images(x)
    surface = ''
    if style == 'press':
        surface = (ROOT / 'tools' / 'examples' / 'masthead.html').read_text(encoding='utf8')
    elif style == 'olu':
        surface = ('<div class="stage scene-olu" aria-hidden="true"><div>Olu<br><em>Olufote.</em>'
                   '<small>The Wealth Pyramid</small></div><div class="pyramid"><i></i><i></i><i></i><i></i></div></div>')
    elif style == 'green':
        surface = ('<div class="stage scene-green"><div class="land"><img src="assets/images/logos/leaf.svg" alt="">'
                   '<strong>Green Pakistan 360</strong><small>Save The Trees</small></div></div>')
    elif gallery:
        cover = gallery[:1]
        if style == 'mobile' and len(gallery) >= 3:
            cover = [gallery[1], gallery[0], gallery[2]]
        shots = ''.join(f'<img src="{url}" alt="{caption}" loading="lazy" decoding="async">'
                        for url, caption in cover)
        if style == 'field':
            shots = '<div class="crop-label"><small>Field reports</small><span lang="ur" dir="rtl">فصل کی صحت</span><strong>Crop health</strong></div>' + shots
        elif style == 'support':
            shots += '<div class="upgrade"><span>Angular 8</span> → <b>Angular 22</b></div>'
        surface = f'<div class="stage scene-{style}"><div class="device">{shots}</div></div>'
    label = cat + (f' · {discipline}' if discipline else '')
    return f"""<article aria-label="{title}" class="project" data-category="{cat}" data-discipline="{discipline}">
      {surface}
      <div class="project-copy">
        <div class="meta">{label}</div>
        <h3>{title}</h3>
        <p>{e(x.get('description'))}</p>
        {tags(x, limit=4)}
        <div class="case-actions">
          <a class="case-link" href="projects/{slug(x)}/" aria-label="View project {title}">View project {icon('right')}</a>
          {live_link(x, card=True)}
        </div>
      </div>
    </article>"""


def image_strip(row):
    shots = images(row)
    if not shots:
        return ''
    slides, previews = [], []
    for i, (url, caption) in enumerate(shots):
        slides.append(f"""<figure class="slide" role="group" aria-label="{i+1} of {len(shots)}">
          <a href="{url}" class="enlarge" aria-label="Enlarge image {i+1} · {caption}">
            <img src="{url}" alt="{caption}" decoding="async" {'fetchpriority="high"' if not i else ''}>
            <span>{icon('expand')}</span>
          </a>
          <figcaption>{caption}</figcaption>
        </figure>""")
        previews.append(f'<button class="pick" aria-label="Show image {i+1} · {caption}" aria-pressed="{str(i==0).lower()}"><img src="{url}" alt=""></button>')
    controls = ''
    if len(shots) > 1:
        layout = ' many' if len(shots) > 3 else ''
        controls = f"""<div class="gallery-bar js{layout}">
          <div class="previews">{''.join(previews)}</div>
          <span class="counter" role="status" aria-atomic="true">1 / {len(shots)}</span>
          <button class="circle earlier" aria-label="Previous image">{icon('right')}</button>
          <button class="circle later" aria-label="Next image">{icon('right')}</button>
        </div>"""
    return f"""<section class="showcase" aria-label="Project gallery" aria-roledescription="carousel">
        <div class="film" tabindex="0" aria-label="Project images">{''.join(slides)}</div>
        {controls}
      </section>"""


def project_page(row, number, rows, source):
    name = e(row['title'])
    heading = name
    brand, separator, subtitle = name.partition(' — ')
    if separator and brand == e(short_title(row)):
        heading = (f'{brand}<span class="sr-only">{separator}</span>'
                   f'<span class="case-subtitle">{subtitle}</span>')
    desc = e(row.get('description'))
    cover = images(row)
    title = f"{row.get('seoTitle') or row['title']} | {AUTHOR}"
    description = row.get('seoDescription') or row['description']
    path = f'projects/{slug(row)}/'
    url = HOME+path
    image, alt = CARD, AUTHOR + ' portfolio'
    for shot in row.get('gallery', []):
        photo = shot.get('image', '')
        if safe(photo) and not urlsplit(photo).path.lower().endswith('.svg'):
            image = photo if photo.startswith('https:') else HOME + photo
            alt = shot.get('caption') or row['title']
            break
    header = source[source.index('<body id="top">'):source.index('  <main id="main">')]
    header = re.sub(r'<a ([^>]*?)href="#(top|projects|about|experience|certifications|contact)"',
                    r'<a \1href="../../#\2"', header)
    header = header.replace('href="../../#projects"', 'href="../../#projects" aria-current="location"')
    resources = source[source.index('  <link rel="icon"'):source.index('</head>')]
    resources = '\n'.join(line for line in resources.splitlines() if 'as="image"' not in line and 'certifications.' not in line)
    actions = []
    live = live_link(row)
    if live:
        actions.append(live)
    if safe(row.get('github')):
        actions.append(link(row['github'], 'Source code'))
    buttons = ''.join(a.replace('<a ', '<a class="pill '+('primary' if not i else 'outline')+'" ',1)
                      for i, a in enumerate(actions))
    media = ''
    if safe(row.get('video')):
        buttons += f'<a href="#video" class="pill outline">Walkthrough {icon("down")}</a>'
        media = f'<video id="video" controls preload="none" playsinline aria-label="{name} walkthrough" src="{safe(row["video"])}"></video>'
    example = row.get('example')
    demo = ''
    if example in EXAMPLES:
        markup = (ROOT / 'tools' / 'examples' / f'{example}.html').read_text(encoding='utf8')
        demo = f'<section id="example"><p class="eyebrow">Interactive example</p>{markup}</section>'
        buttons += f'<a class="pill outline" href="#example">Try example {icon("down")}</a>'
    note = row.get('liveNote') or ('The portal is for account holders.' if row.get('access') else '')
    lock = icon('lock') if row.get('access') else ''
    access = f'<p class="login-note">{lock}{e(note)}</p>' if live and note else ''
    fields = e(row.get('role')) or ' · '.join(e(row[k]) for k in ('category','discipline') if row.get(k))
    points = ''.join(f'<p>{e(s)}</p>' for s in row.get('points', []))
    steps = ''
    if row.get('architecture'):
        actions = ''.join(f'<li>{e(s.strip())}</li>' for s in row['architecture'].split('→'))
        steps = f'<h3>Workflow</h3><ol class="steps">{actions}</ol>'
    prev_row, next_row = rows[number-1], rows[(number+1) % len(rows)]
    navigation = f"""<div class="neighbors" aria-label="Browse projects">
        <a rel="prev" href="../{slug(prev_row)}/"><small>Previous project</small><strong>{icon("right")} {e(short_title(prev_row))}</strong></a>
        <a rel="next" href="../{slug(next_row)}/"><small>Next project</small><strong>{e(short_title(next_row))} {icon("right")}</strong></a>
      </div>""" if len(rows)>1 else ''
    crumbs = {'@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': AUTHOR, 'item': HOME},
        {'@type': 'ListItem', 'position': 2, 'name': row['title'], 'item': url}
    ]}
    work = {'@type': 'CreativeWork', '@id': url+'#project', 'name': row['title'],
            'url': url, 'description': row['description'], 'keywords': row.get('tags', []),
            'image': image, 'author': {'@type': 'Person', '@id': HOME+'#person', 'name': AUTHOR, 'url': HOME}}
    page = {'@type': 'WebPage', '@id': url+'#page', 'url': url, 'name': title,
            'inLanguage': 'en', 'isPartOf': {'@id': HOME+'#website'},
            'mainEntity': work, 'breadcrumb': crumbs}
    head = page_metadata(title, description, url, image, alt, page)
    section_title = 'What I’m <em>building.</em>' if row.get('style') == 'green' else 'What I <em>built.</em>'
    content = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark">
  <meta name="author" content="{AUTHOR}">
  {head}
{resources}
  <link rel="stylesheet" href="assets/css/project.css?v=4">
  <script src="assets/js/gallery.js?v=3" defer></script>
</head>
{header}
  <main id="main" class="case-page wrap">
    <div class="breadcrumb">
      <a href="../../#projects">{icon("right")} All projects</a>
      <span>Project {number+1:02} / {len(rows):02}</span>
    </div>
    <section class="case-intro tone-{e(row.get('style'))}" aria-labelledby="case-title">
      <div class="case-text">
        <p class="eyebrow">{fields}</p>
        <h1 id="case-title">{heading}</h1>
        <p class="case-summary">{desc}</p>
        <h2>Skills &amp; tools</h2>
        {tags(row)}
        <div class="buttons">{buttons}</div>
        {access}
      </div>
      {image_strip(row)}
    </section>
    <section class="case-body {'has-example' if demo else ''}">
      <div class="story-copy">
        <h2>{section_title}</h2>
        {points}
        {steps}
      </div>
      {demo}
      {media}
    </section>
    {navigation}
    <div class="case-end"><a href="../../#projects">All projects</a><a href="../../#contact">Discuss a project {icon()}</a></div>
  </main>
  <dialog id="lightbox" aria-label="Enlarged project images">
    <div class="light-top"><span class="light-label" role="status"></span>
      <a id="original" target="_blank" rel="noopener noreferrer" href="{cover[0][0] if cover else '../../'}">Full size {icon()}</a>
      <button class="circle" aria-label="Close gallery">{icon("plus")}</button>
    </div>
    <div class="light-canvas"></div>
    <div class="light-bottom">
      <button class="circle earlier" aria-label="Previous image">{icon("right")}</button>
      <span class="counter"></span>
      <button class="circle later" aria-label="Next image">{icon("right")}</button>
    </div>
  </dialog>
</body>
</html>
"""
    content = re.sub(r'(href|src)="assets/', r'\1="../../assets/', content)
    folder = ROOT / path
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'index.html').write_text(content, encoding='utf8')


def write_redirect(path):
    """GitHub Pages serves static HTML. Keep the former shared URLs usable."""
    folder = ROOT / LEGACY / path
    folder.mkdir(parents=True, exist_ok=True)
    target = HOME + path
    # The destination is fixed at build time. Preserve section anchors and filters.
    (folder/'index.html').write_text(f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>{AUTHOR} | Portfolio moved</title>
  <link rel="canonical" href="{target}">
  <meta http-equiv="refresh" content="0; url={target}">
  <script>if (location.search || location.hash) location.replace("{target}" + location.search + location.hash)</script>
</head>
<body><a href="{target}">Visit the new portfolio page</a></body>
</html>
""", encoding='utf8')


def build_project_pages(rows, html):
    names = [slug(x) for x in rows]
    if len(set(names)) != len(names):
        raise ValueError('Each project needs a unique slug')
    for i, row in enumerate(rows):
        project_page(row, i, rows, html)
    paths = [''] + [f'projects/{name}/' for name in names]
    for path in paths:
        write_redirect(path)
    (ROOT/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {HOME}sitemap.xml\n', encoding='utf8')
    urls = [HOME + path for path in paths]
    entries = ''.join(f'  <url><loc>{url}</loc></url>\n' for url in urls)
    (ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+entries+'</urlset>\n', encoding='utf8')



def role(x, projects):
    points = ''.join(f'<li>{e(t)}</li>' for t in x.get('points', []))
    url = x.get('proof')
    project = next((p for p in projects if url and url in (p.get('github'), p.get('live'))), None)
    if project:
        proof = f'<a href="projects/{slug(project)}/">View {e(project["title"])} {icon("right")}</a>'
    else:
        proof = link(url, 'Related project')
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


def page_metadata(title, desc, url, image, alt, page):
    homepage = url == HOME
    kind = 'profile' if homepage else 'article'
    dimensions = ''
    if image == CARD:
        dimensions = ('\n  <meta property="og:image:width" content="1200">'
                      '\n  <meta property="og:image:height" content="630">')
    website = {'@type': 'WebSite', '@id': HOME+'#website', 'name': AUTHOR, 'url': HOME}
    graph = {'@context': 'https://schema.org', '@graph': [website, page]}
    data = json.dumps(graph, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')
    return f"""<title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <link rel="canonical" href="{e(url)}">
  <meta property="og:type" content="{kind}">
  <meta property="og:site_name" content="{AUTHOR}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(desc)}">
  <meta property="og:url" content="{e(url)}">
  <meta property="og:image" content="{e(image)}">{dimensions}
  <meta property="og:image:alt" content="{e(alt)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(desc)}">
  <meta name="twitter:image" content="{e(image)}">
  <meta name="twitter:image:alt" content="{e(alt)}">
  <script type="application/ld+json">{data}</script>"""


def metadata(site):
    title, desc = site['seoTitle'], site['seoDescription']
    person = {'@type': 'Person', '@id': HOME+'#person', 'name': AUTHOR, 'url': HOME,
              'image': HOME+'assets/images/hamza-portrait.webp',
              'jobTitle': 'AI Engineer & Full-Stack Developer', 'description': desc,
              'workLocation': {'@type': 'Place', 'name': site['location']},
              'knowsAbout': [skill for group in items('skills') for skill in group.get('items', [])],
              'sameAs': SOCIAL}
    page = {'@type': 'ProfilePage', '@id': HOME+'#profile', 'url': HOME,
            'name': title, 'description': desc, 'inLanguage': 'en',
            'isPartOf': {'@id': HOME+'#website'}, 'mainEntity': person}
    return page_metadata(title, desc, HOME, CARD, AUTHOR + ', AI Engineer and Full-Stack Developer', page)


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
        'EXPERIENCE': '\n'.join(role(x, projects) for x in items('experience')),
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
    build_project_pages(projects, html)
    INDEX.write_text(html, encoding='utf8')
    print(f'Built {len(projects)} projects and {len(certs)} credentials.')


if __name__ == '__main__':
    build()
