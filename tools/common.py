"""Small, dependency-free publication primitives. No network access."""
from pathlib import Path
from html import escape
from urllib.parse import urlsplit, unquote
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*\Z')
IMAGES = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}
TAGS = set('section div p span em strong i b h2 h3 h4 h5 h6 blockquote hr br img a ol ul li dl dt dd sup sub pre code table caption thead tbody tr th td aside figure figcaption'.split())

def require(ok, message):
    if not ok:
        raise ValueError(message)

def local_file(root, name):
    root = Path(root).resolve()
    require(isinstance(name, str) and name and '\\' not in name, 'Nieprawidłowa ścieżka pliku')
    path = root / name
    require(not Path(name).is_absolute() and '..' not in Path(name).parts, 'Ścieżka poza katalogiem')
    require(not any(p.is_symlink() for p in [path, *path.parents] if p != root), 'Symlinki są zabronione')
    require(path.resolve().is_relative_to(root) and path.is_file(), f'Brak pliku: {name}')
    return path

def xml(data):
    if isinstance(data, bytes):
        data = data.decode('utf-8-sig')
    require('<!DOCTYPE' not in data.upper() and '<!ENTITY' not in data.upper(), 'DTD/encje są niedozwolone')
    return ET.fromstring(data)

def tag(node):
    return node.tag.rsplit('}', 1)[-1]

def https(value):
    require(isinstance(value, str) and not re.search(r'[\s\\\x00-\x1f]', value), 'Nieprawidłowy URL')
    u = urlsplit(value)
    require(u.scheme == 'https' and u.hostname and not u.username and not u.password, 'Wymagany HTTPS bez danych logowania')
    return u

def fragment(text):
    """Strict safe XHTML fragment. Unsupported markup fails instead of losing prose."""
    node = xml('<div>' + text + '</div>')
    for el in node.iter():
        require(tag(el) in TAGS, f'Niedozwolony element HTML: {tag(el)}')
        for k, v in el.attrib.items():
            require(k in {'id', 'class', 'href', 'src', 'alt', 'title', 'lang', 'colspan', 'rowspan'}, f'Niedozwolony atrybut: {k}')
            if k == 'class':
                require(v in {'scene', 'italic', 'bold', 'align-center'}, 'Nieobsługiwana klasa HTML')
            if k in {'href', 'src'}:
                u = urlsplit(v)
                require(not v.startswith('//') and '\\' not in v and not re.search(r'[\x00-\x20]', v), 'Nieprawidłowy odnośnik')
                if u.scheme:
                    require(k == 'href' and u.scheme in {'https', 'http', 'mailto'}, 'Niebezpieczny URL lub zdalny obraz')
                else:
                    require(not u.netloc and '..' not in Path(unquote(u.path)).parts and not u.path.startswith('/'), 'Odnośnik poza treścią')
        if tag(el) == 'img':
            require('src' in el.attrib and 'alt' in el.attrib, 'Obraz wymaga src i alt')
    return node

def serialize(node):
    text = ET.tostring(node, encoding='unicode', short_empty_elements=False)
    return re.sub(r'(<(?:hr|br|img)\b[^>]*?)></(?:hr|br|img)>', r'\1 />', text)

E = lambda s: escape(str(s), quote=True)
