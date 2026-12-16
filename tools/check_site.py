"""Check the built page and its local links with the Python standard library."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.links = []
        self.counts = Counter()

    def handle_starttag(self, tag, attrs):
        el = dict(attrs)
        if 'id' in el:
            if el['id'] in self.ids:
                raise ValueError('Duplicate id ' + el['id'])
            self.ids.add(el['id'])
        for key in ('src', 'href'):
            if el.get(key):
                self.links.append(el[key])
        if tag == 'article':
            self.counts.update(el.get('class', '').split())
        if tag == 'img' and 'alt' not in el:
            raise ValueError('Missing image alternative')
        if tag == 'h1':
            self.counts['h1'] += 1

    def verify(self):
        if self.counts['h1'] != 1:
            raise ValueError('The page needs one main heading')
        for link in self.links:
            url = urlsplit(link)
            if url.scheme in {'mailto', 'https'}:
                continue
            if link.startswith('#') and url.fragment in self.ids:
                continue
            if not url.scheme and not url.netloc and (ROOT / url.path).is_file():
                continue
            raise ValueError('Unresolved local link ' + link)
        for name, cls in [('projects', 'project'), ('experience', 'job'), ('certificates', 'credential')]:
            items = json.loads((ROOT / 'content' / (name+'.json')).read_text(encoding='utf8'))
            if self.counts[cls] != sum(1 for x in items if x.get('visible', True)):
                raise ValueError('Rebuild the page after editing ' + name)


if __name__ == '__main__':
    page = Page()
    page.feed((ROOT/'index.html').read_text(encoding='utf8'))
    page.close()
    page.verify()
    print('Portfolio section counts, anchors and asset links are valid.')
