"""Verify the homepage and every visible project after building the site."""
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.counts = Counter()
        self.cards = []
        self.live_links = []
        self.feed(path.read_text(encoding="utf8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        el = dict(attrs)
        if 'id' in el:
            if el['id'] in self.ids:
                raise ValueError(f'{self.path}: duplicate id {el["id"]}')
            self.ids.add(el['id'])
        for key in ('src', 'href'):
            if el.get(key):
                self.links.append(el[key])
        self.counts.update(el.get('class', '').split())
        if 'case-link' in el.get('class', '').split():
            self.cards.append(el['href'])
        if 'live-link' in el.get('class', '').split():
            self.live_links.append(el['href'])
        if tag == 'img' and 'alt' not in el:
            raise ValueError('Missing image alternative')
        if tag == 'h1':
            self.counts['h1'] += 1

    def verify(self, pages):
        if self.counts['h1'] != 1:
            raise ValueError(f'{self.path}: expected a single main heading')
        for link in self.links:
            url = urlsplit(link)
            if url.scheme in {'mailto', 'https'}:
                continue
            target = (self.path.parent / url.path).resolve() if url.path else self.path
            if target.is_dir():
                target /= 'index.html'
            if (url.scheme or url.netloc or not target.is_relative_to(ROOT) or not target.is_file()
                    or (url.fragment and (target not in pages or url.fragment not in pages[target].ids))):
                raise ValueError(f'{self.path}: unresolved local link {link}')


def check():
    index = Page(ROOT / 'index.html')
    for name, cls in [('projects', 'project'), ('experience', 'job'), ('certificates', 'credential')]:
        items = json.loads((ROOT / 'content' / (name+'.json')).read_text(encoding='utf8'))
        if index.counts[cls] != sum(1 for x in items if x.get('visible', True)):
            raise ValueError('Rebuild the page after editing ' + name)
    if len(set(index.cards)) != index.counts['project'] or len(index.cards) != index.counts['project']:
        raise ValueError('Expected one unique page per project')
    pages = {index.path: index}
    work = json.loads((ROOT/'content/projects.json').read_text(encoding='utf8'))
    visible = [row for row in work if row.get('visible', True)]
    expected = [row['live'] for row in visible if row.get('live')]
    if Counter(index.live_links) != Counter(expected):
        raise ValueError('Homepage live links do not match the project list')
    sitemap = (ROOT/'sitemap.xml').read_text(encoding='utf8')
    for route, row in zip(index.cards, sorted(visible, key=lambda item: int(item.get('order') or 999))):
        detail = Page(ROOT / route / 'index.html')
        if row.get('slug') and route != f"projects/{row['slug']}/":
            raise ValueError('Incorrect project route for ' + row['title'])
        for field in ('live', 'github'):
            if row.get(field) and row[field] not in detail.links:
                raise ValueError(f'Missing {field} destination for {route}')
        if route not in sitemap or 'case-title' not in detail.ids:
            raise ValueError('Missing project title or sitemap entry for ' + route)
        if detail.counts['slide'] != detail.counts['enlarge']:
            raise ValueError('Missing full-size image for ' + route)
        if detail.counts['slide'] > 1 and detail.counts['slide'] != detail.counts['pick']:
            raise ValueError('Missing gallery controls for ' + route)
        pages[detail.path] = detail
    for page in pages.values():
        page.verify(pages)
    print(f'Checked {len(pages)} pages, local links, galleries and section counts.')


if __name__ == '__main__':
    check()
