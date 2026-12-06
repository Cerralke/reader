"""Conservative EPUB 2/3 XHTML importer. Writes only to a new private staging directory."""
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, unquote
from zipfile import ZipFile
from hashlib import sha256
import json
import posixpath
import re
import stat
import xml.etree.ElementTree as ET
from common import require, xml, tag, E, TAGS, IMAGES, serialize, fragment


def resolve(base, ref):
    u = urlsplit(ref)
    require(not u.scheme and not u.netloc and not u.query and '\\' not in ref, f'Zewnętrzny lub nieprawidłowy zasób: {ref}')
    path = posixpath.normpath(posixpath.join(posixpath.dirname(base), unquote(u.path))) if u.path else base
    require(not path.startswith(('../', '/')) and path != '..' and '\\' not in path, 'Zasób poza EPUB')
    return path, unquote(u.fragment)


def convert(source, output):
    output = Path(output)
    require(not output.exists() and not output.is_symlink(), 'Staging już istnieje; wybierz nowy katalog lub zachowaj poprzedni import')
    warnings, images, documents = [], {}, {}
    with ZipFile(source) as z:
        infos = z.infolist()
        require(len(infos) <= 5000 and sum(i.file_size for i in infos) <= 100 * 1024**2, 'EPUB przekracza limit rozpakowania')
        names = set()
        for i in infos:
            name = i.filename
            require(not name.startswith('/') and '\\' not in name and '..' not in PurePosixPath(name).parts, 'Niebezpieczna ścieżka ZIP')
            require(name not in names and posixpath.normpath(name) == name.rstrip('/'), 'Niejednoznaczna ścieżka ZIP')
            names.add(name)
            require(not stat.S_ISLNK(i.external_attr >> 16) and not i.flag_bits & 1, 'Symlink lub szyfrowanie ZIP')
            require(i.file_size <= 25 * 1024**2 and i.file_size / max(1, i.compress_size) <= 200, 'Zbyt duży plik lub współczynnik kompresji')
        require(z.read('mimetype') == b'application/epub+zip', 'Brak poprawnego mimetype EPUB')
        require('META-INF/encryption.xml' not in names, 'Szyfrowany EPUB nie jest obsługiwany (także obfuskacja fontów)')
        container = xml(z.read('META-INF/container.xml'))
        opf_name = next((e.get('full-path') for e in container.iter() if tag(e) == 'rootfile'), None)
        require(opf_name in names, 'Brak OPF')
        opf = xml(z.read(opf_name))
        require(tag(opf) == 'package' and opf.get('version','').split('.')[0] in {'2','3'}, 'Wymagany pakiet EPUB 2/3')
        require(not any(tag(e) == 'meta' and e.get('property') == 'rendition:layout' and (e.text or '').strip() == 'pre-paginated' for e in opf.iter()), 'EPUB fixed-layout nie jest obsługiwany')
        manifest = {}
        for e in opf.iter():
            if tag(e) == 'item':
                require(e.get('id') not in manifest, 'Duplikat ID manifestu')
                name, _ = resolve(opf_name, e.get('href', ''))
                require(name in names, f'Brak zasobu manifestu: {name}')
                manifest[e.get('id')] = (name, e.get('media-type'), e.get('properties', ''))
        spine = [e for e in opf.iter() if tag(e) == 'itemref']
        require(spine, 'Puste spine')
        ordered = []
        for e in spine:
            require(e.get('idref') in manifest, 'Brak pozycji spine w manifeście')
            name, media, props = manifest[e.get('idref')]
            require(media == 'application/xhtml+xml' and name not in documents, 'Nieobsługiwany/zdublowany dokument spine')
            tree = xml(z.read(name))
            body = next((x for x in tree.iter() if tag(x) == 'body'), None)
            require(body is not None, f'Brak body: {name}')
            prefix = f'ch-{len(ordered)+1}'
            ids = {}
            for x in body.iter():
                if x.get('id'):
                    require(x.get('id') not in ids, 'Duplikat ID w rozdziale')
                    ids[x.get('id')] = prefix + '-' + sha256(x.get('id').encode()).hexdigest()[:12]
            documents[name] = (body, prefix, ids)
            ordered.append(name)
        heading_levels = {name: min((int(tag(x)[1]) for x in body.iter() if re.fullmatch(r'h[1-6]', tag(x))), default=1) for name, (body, prefix, ids) in documents.items()}
        # Read both navigation formats; headings are fallback for documents absent in nav.
        labels = {}
        for name, media, props in manifest.values():
            if 'nav' in props.split():
                nav = xml(z.read(name))
                for n in nav.iter():
                    if tag(n) == 'nav' and any(v == 'toc' for k, v in n.attrib.items() if k.endswith('}type') or k == 'type'):
                        for a in n.iter():
                            if tag(a) == 'a' and a.get('href'):
                                path, anchor = resolve(name, a.get('href'))
                                labels.setdefault((path, anchor), ''.join(a.itertext()).strip())
            if media == 'application/x-dtbncx+xml':
                ncx = xml(z.read(name))
                for n in ncx.iter():
                    if tag(n) == 'navPoint':
                        label = next((''.join(x.itertext()).strip() for x in n if tag(x) == 'navLabel'), '')
                        ref = next((x.get('src') for x in n if tag(x) == 'content'), '')
                        if ref:
                            labels.setdefault(resolve(name, ref), label)
        # Only simple, explicitly supported CSS declarations are translated.
        classes = {}
        def declarations(style):
            mapped = []
            for declaration in style.split(';'):
                if not declaration.strip():
                    continue
                key, sep, value = declaration.partition(':')
                key, value = key.strip().lower(), value.strip().lower()
                require(sep, 'Nieprawidłowy CSS')
                mapping = {('font-style', 'italic'): 'italic', ('font-weight', 'bold'): 'bold', ('font-weight', '700'): 'bold', ('text-align', 'center'): 'align-center'}
                if (key, value) in mapping:
                    mapped.append(mapping[key, value])
                elif key in {'margin', 'margin-top', 'margin-bottom', 'padding', 'text-indent', 'font-size', 'font-family', 'line-height', 'color', 'background-color'} and not re.search(r'url|expression|[{}@]', value):
                    warnings.append(f'Pomijana własność układu CSS: {key}')
                else:
                    raise ValueError(f'Nieobsługiwany CSS: {key}: {value}; wymaga opracowania redakcyjnego')
            return mapped
        def css(text):
            text = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
            for selectors, style in re.findall(r'([^{}]+)\{([^{}]*)\}', text):
                mapped = declarations(style)
                for selector in selectors.split(','):
                    selector = selector.strip()
                    require(re.fullmatch(r'(?:[a-z]+)?\.[\w-]+|[a-z][a-z0-9]*', selector), f'Nieobsługiwany selektor CSS: {selector}')
                    classes.setdefault(selector, []).extend(mapped)
            require(not re.sub(r'[^{}]+\{[^{}]*\}', '', text).strip(), 'Nieobsługiwana struktura CSS')
        for name, media, props in manifest.values():
            if media == 'text/css':
                css(z.read(name).decode('utf-8-sig'))
        for name in ordered:
            tree = xml(z.read(name))
            for el in tree.iter():
                if tag(el) == 'style':
                    css(''.join(el.itertext()))
        toc = []
        def render(el, doc):
            t = tag(el)
            require(not any(k.lower().startswith('on') for k in el.attrib), 'Aktywny atrybut EPUB')
            if t in {'script', 'iframe', 'object', 'form', 'input', 'video', 'audio', 'svg', 'math'}:
                raise ValueError(f'Nieobsługiwany/aktywny element: {t}; import zatrzymany')
            outtag = 'h'+str(min(6, int(t[1])+2-heading_levels[doc])) if re.fullmatch(r'h[1-6]',t) else {'body':'div'}.get(t,t)
            require(outtag in TAGS, f'Nieobsługiwany element EPUB: {t}')
            attrs = {}
            body, prefix, ids = documents[doc]
            if el.get('id'):
                attrs['id'] = ids[el.get('id')]
            for key in ['alt', 'title', 'lang', 'colspan', 'rowspan']:
                if el.get(key) is not None:
                    attrs[key] = el.get(key)
            mapped = classes.get(t, [])[:]
            for c in el.get('class', '').split():
                mapped += classes.get('.' + c, []) + classes.get(t + '.' + c, [])
                if c in {'scene', 'scene-break', 'separator'}:
                    mapped.append('scene')
                elif '.' + c not in classes and t + '.' + c not in classes:
                    raise ValueError(f'Nieznana klasa EPUB: {c}')
            if el.get('style'):
                mapped += declarations(el.get('style'))
            # Nested semantic wrappers support combined italic/bold classes.
            if 'scene' in mapped:
                attrs['class'] = 'scene'
            elif 'align-center' in mapped:
                attrs['class'] = 'align-center'
            if el.get('href'):
                ref = el.get('href')
                u = urlsplit(ref)
                if u.scheme:
                    require(u.scheme in {'https', 'http', 'mailto'} and not re.search(r'[\x00-\x20]', ref), 'Niebezpieczny link EPUB')
                    attrs['href'] = ref
                else:
                    dest, anchor = resolve(doc, ref)
                    require(dest in documents, f'Link do dokumentu poza spine: {ref}')
                    _, target, target_ids = documents[dest]
                    require(not anchor or anchor in target_ids, f'Brak kotwicy: {ref}')
                    attrs['href'] = '#' + (target_ids[anchor] if anchor else target)
            if t == 'img':
                require(el.get('src') and 'alt' in el.attrib, 'Obraz EPUB wymaga src i alt')
                name, _ = resolve(doc, el.get('src'))
                ext = Path(name).suffix.lower()
                require(ext in IMAGES and name in names, 'Nieobsługiwany obraz')
                data = z.read(name)
                target = 'images/' + sha256(data).hexdigest()[:20] + ext
                images[target] = data
                attrs['src'] = target
            result = ET.Element(outtag, attrs)
            result.text = el.text
            for child in el:
                new = render(child, doc)
                new.tail = child.tail
                result.append(new)
            for style, wrapper in [('italic', 'em'), ('bold', 'strong')]:
                if style in mapped:
                    outer = ET.Element(wrapper)
                    outer.text, result.text = result.text, None
                    for child in list(result):
                        result.remove(child)
                        outer.append(child)
                    result.append(outer)
            return result
        chunks = []
        for index, name in enumerate(ordered):
            body, prefix, ids = documents[name]
            heading = next((''.join(e.itertext()).strip() for e in body.iter() if tag(e) in {'h1','h2'}), f'Rozdział {index+1}')
            label = labels.get((name, ''), next((v for (p, a), v in labels.items() if p == name), heading))
            toc.append({'id': prefix, 'title': label})
            rendered = render(body, name)
            if not any(tag(e) in {'h2','h3','h4','h5','h6'} for e in rendered.iter()):
                h = ET.Element('h2'); h.text = label; rendered.insert(0, h)
            chunks.append(f'<section id="{prefix}">{serialize(rendered)}</section>')
        text = '\n'.join(chunks)
        fragment(text)
        metadata = {key: next((''.join(e.itertext()).strip() for e in opf.iter() if tag(e) == key), fallback) for key, fallback in [('title','Podgląd książki'),('creator','Autor'),('language','pl')]}
        report = {'metadata': metadata, 'spineDocuments': len(ordered), 'chapters': toc, 'images': len(images), 'warnings': sorted(set(warnings)), 'omittedSpineDocuments': 0}
    # No writes until the entire archive has passed validation.
    output.mkdir(parents=True)
    (output/'body.html').write_text(text, encoding='utf-8')
    for name, data in images.items():
        (output/name).parent.mkdir(exist_ok=True)
        (output/name).write_bytes(data)
    (output/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    return report
