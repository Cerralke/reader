#!/usr/bin/env python3
"""Local static library publisher. Python 3.11+, standard library only."""
import argparse
from datetime import date
import json
from pathlib import Path
import shutil
from string import Template
import tempfile
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from zipfile import BadZipFile
from common import ROOT, SLUG, IMAGES, E, require, local_file, https, fragment, serialize, tag

RESERVED = {'assets','informacje','regulamin','prywatnosc','dostawa-i-reklamacje','404'}
LEGAL = {'regulamin','prywatnosc','dostawa-i-reklamacje'}


def load_catalog(path, root=ROOT):
    data = json.loads(local_file(root, str(Path(path).relative_to(root)) if Path(path).is_absolute() else str(path)).read_text())
    site = data['site']
    for key in ['title', 'author', 'origin']:
        require(isinstance(site.get(key), str) and site[key].strip(), f'Wymagane site.{key}')
    u = https(site['origin'])
    require(u.path in {'','/'} and not u.query and not u.fragment, 'origin musi być samą domeną HTTPS')
    site['origin'] = site['origin'].rstrip('/')
    require(type(site.get('salesReady')) is bool, 'salesReady musi być boolean')
    series = {}
    for s in data['series']:
        require(SLUG.fullmatch(s['id']) and s['id'] not in series and s['name'].strip(), 'Nieprawidłowy/zdublowany cykl')
        series[s['id']] = s['name']
    slugs, volumes = set(), set()
    for book in data['books']:
        slug = book['slug']
        require(SLUG.fullmatch(slug) and slug not in slugs | RESERVED, 'Nieprawidłowy/zdublowany slug')
        slugs.add(slug)
        for field in ['title', 'blurb', 'language']:
            require(isinstance(book.get(field), str) and book[field].strip(), f'Brak {field}: {slug}')
        require(re_language(book['language']), 'Nieprawidłowy język')
        require(type(book.get('published')) is bool, 'published musi być boolean')
        require(isinstance(book.get('seo',{}).get('description'), str) and book['seo']['description'].strip(), 'Brak opisu SEO')
        sid, volume = book.get('seriesId'), book.get('volume')
        require((sid is None and volume is None) or (sid in series and type(volume) is int and volume>0), 'Nieprawidłowy cykl/tom')
        if sid:
            require((sid,volume) not in volumes, 'Zdublowany numer tomu'); volumes.add((sid,volume))
        cover = local_file(root, book['cover'])
        require(cover.suffix.lower() in IMAGES, 'Nieobsługiwana okładka')
        online = book['online']
        require(type(online.get('enabled')) is bool and type(online.get('rightsConfirmed')) is bool, 'Nieprawidłowe flagi online')
        if online.get('body'):
            require(online['rightsConfirmed'], 'Tekst w repo wymaga potwierdzonych praw, także bez publikacji')
            local_file(root, online['body'])
        if online['enabled']:
            require(online['rightsConfirmed'] and online.get('body') and online.get('confirmedOn'), 'Brak potwierdzenia praw lub treści online')
            date.fromisoformat(online['confirmedOn'])
        require(isinstance(book.get('sales'),list), 'sales musi być listą')
        for sale in book['sales']:
            require(type(sale.get('enabled')) is bool and type(sale.get('complianceConfirmed')) is bool, 'Nieprawidłowe flagi sprzedaży')
            require(sale.get('kind') in {'epub','ebook','paper'} and sale.get('label','').strip() and sale.get('provider','').strip(), 'Nieprawidłowy kanał')
            if sale.get('url'):
                url = https(sale['url'])
                if sale['provider'] == 'stripe':
                    require(url.hostname == 'buy.stripe.com' and url.path != '/', 'Stripe wymaga Payment Link buy.stripe.com')
            if sale.get('priceMinor') is not None:
                require(type(sale['priceMinor']) is int and sale['priceMinor']>0 and sale.get('currency') in {'PLN','EUR','USD','GBP'}, 'Nieprawidłowa cena/waluta')
    legal = data.get('legal', [])
    require(isinstance(legal, list), 'legal musi być listą')
    seen = set()
    for page in legal:
        require(page['slug'] in LEGAL and page['slug'] not in seen and page['title'].strip(), 'Nieprawidłowa strona informacyjna')
        require(type(page.get('approved')) is bool, 'approved musi być boolean')
        seen.add(page['slug'])
        local_file(root,page['body'])
    if site['salesReady']:
        require(LEGAL <= {p['slug'] for p in legal if p['approved']}, 'Sprzedaż wymaga zatwierdzonych informacji prawnych')
    return data, series


def re_language(value):
    import re
    return re.fullmatch(r'[a-z]{2,8}(?:-[a-zA-Z0-9]{1,8})*',value)


def sales(book, site, epub_only=False):
    if not site['salesReady']:
        return ''
    links=[]
    for s in book['sales']:
        if not (s['enabled'] and s['complianceConfirmed'] and s.get('url')):
            continue
        if epub_only and s['kind'] != 'epub':
            continue
        if s['kind'] == 'epub' and (not s.get('priceMinor') or not s.get('currency')):
            continue
        label = 'Kup EPUB' if s['kind'] == 'epub' else s['label']
        if s.get('priceMinor'):
            amount=s['priceMinor']; currency='zł' if s['currency']=='PLN' else s['currency']
            label += f' — {amount//100},{amount%100:02d} {currency}'
        links.append(f'<a class="action" href="{E(s["url"])}">{E(label)}</a>')
    return ''.join(links)


def generate(catalog='catalog/library.json', output='public', root=ROOT, noindex=None):
    root = Path(root).resolve()
    require(not Path(output).is_absolute() and '..' not in Path(output).parts, 'Wyjście poza repozytorium')
    target = root / output
    require(not target.is_symlink() and (target == root/'public' or (target.parent.resolve().is_relative_to(root/'private') and target.name != 'private')), 'Wyjście musi być public/ lub podkatalogiem private/')
    require(not any(p.is_symlink() for p in [target, *target.parents]), 'Symlink wyjścia')
    data, series=load_catalog(catalog,root)
    site=data['site']; books=[b for b in data['books'] if b['published']]
    def template(name, **values):
        return Template(local_file(ROOT, 'web/templates/'+name+'.html').read_text()).substitute(values)
    legal_links='<a href="/informacje/">Informacje</a>'
    for p in data.get('legal',[]):
        if p['approved']:
            legal_links+=f'<a href="/{p["slug"]}/">{E(p["title"])}</a>'
    pages={}; assets={}
    def page(path,title,description,content,language='pl',cover=None,reader=False,og_type='website'):
        image = f'<meta property="og:image" content="{E(site["origin"]+cover)}"><meta property="og:image:alt" content="{E(title)}">' if cover else ''
        pages[path+'index.html' if not path or path.endswith('/') else path]=template('page',language=E(language),title=E(title),description=E(description),canonical=E(site['origin']+'/'+path),og_image=image,og_type=og_type,site_title=E(site['title']),author=E(site['author']),stylesheet='reader.css' if reader else 'site.css',legal_links=legal_links,content=content)
    def cover_url(b):
        src=local_file(root,b['cover']); dest='assets/books/'+b['slug']+'/cover'+src.suffix.lower(); assets[dest]=src.read_bytes(); return '/'+dest
    covers={b['slug']:cover_url(b) for b in books}
    def series_label(b):
        return f'{series[b["seriesId"]]} · tom {b["volume"]}' if b.get('seriesId') else 'Książka samodzielna'
    groups=''
    for sid, label in [*series.items(), (None,'Poza cyklami')]:
        members=sorted([b for b in books if b.get('seriesId')==sid],key=lambda b:(b.get('volume') or 0,b['title']))
        if not members: continue
        groups+=f'<section><h2>{E(label)}</h2><ul class="books">'
        for b in members:
            groups+=f'<li><a href="/{b["slug"]}/"><img src="{covers[b["slug"]]}" alt="Okładka: {E(b["title"])}"><h3>{E(b["title"])}</h3></a><p class="muted">{E(series_label(b))}</p></li>'
        groups+='</ul></section>'
    if not books:
        groups='<p class="intro">Katalog jest przygotowywany. Książki pojawią się po zakończeniu prac wydawniczych.</p>'
    page('',site['title'],'Książki: '+site['author']+'. Biblioteka pełnych tekstów dostępnych bezpłatnie online.',template('catalog',site_title=E(site['title']),author=E(site['author']),groups=groups))
    for b in books:
        slug=b['slug']; purchase=sales(b,site)
        online=b['online']['enabled']
        action=f'<a class="action" href="/{slug}/czytaj/">Czytaj za darmo online</a>' if online else ''
        pub=''
        for key,label in [('publisher','Wydawca'),('year','Rok wydania'),('isbn','ISBN')]:
            if b.get('publication',{}).get(key): pub+=f'<dt>{label}</dt><dd>{E(b["publication"][key])}</dd>'
        page(slug+'/',b['title']+' — '+site['author'],b['seo']['description'],template('card',cover=covers[slug],cover_alt=E('Okładka: '+b['title']),series=E(series_label(b)),book_title=E(b['title']),author=E(site['author']),blurb=E(b['blurb']),publication=pub,actions=action+purchase),b['language'],covers[slug],og_type='book')
        if online:
            source=local_file(root,b['online']['body']); body=fragment(source.read_text())
            toc=[]
            for i,section in enumerate(list(body)):
                require(tag(section)=='section' and section.get('id'), 'Treść wymaga sekcji z unikalnymi id')
                heading=next((x for x in section.iter() if tag(x).startswith('h') and tag(x)[1:].isdigit()),None)
                require(heading is not None,'Sekcja bez nagłówka')
                toc.append(f'<li><a href="#{E(section.get("id"))}">{E("".join(heading.itertext()))}</a></li>')
            require(toc,'Brak rozdziałów')
            for el in body.iter():
                if tag(el)=='img':
                    src=local_file(source.parent,el.get('src')); require(src.suffix.lower() in IMAGES,'Nieobsługiwany obraz')
                    dest=f'assets/books/{slug}/'+el.get('src'); assets[dest]=src.read_bytes(); el.set('src','/'+dest)
            text=E(body.text or '')+''.join(serialize(x) for x in body)
            content=template('reader',slug=slug,book_title=E(b['title']),author=E(site['author']),purchase=('<div class="reading-actions">'+sales(b,site,True)+'</div>') if sales(b,site,True) else '',toc=''.join(toc),body=text)
            page(slug+'/czytaj/','Czytaj: '+b['title'],b['seo']['description'],content,b['language'],covers[slug],reader=True,og_type='book')
    info=local_file(ROOT,'content/legal/informacje.html').read_text()
    page('informacje/','Informacje — '+site['title'],'Informacje o bibliotece i dostępnych wydaniach.','<div class="prose"><h1>Informacje</h1>'+info+'</div>')
    for p in data.get('legal',[]):
        if p['approved']:
            body=fragment(local_file(root,p['body']).read_text())
            page(p['slug']+'/',p['title'],p['title'],'<div class="prose"><h1>'+E(p['title'])+'</h1>'+''.join(serialize(x) for x in body)+'</div>')
    sitemap=['/'+p.removesuffix('index.html') for p in pages]
    page('404.html','Nie znaleziono strony','Nie znaleziono strony.','<h1>Nie znaleziono strony</h1><p><a href="/">Wróć do biblioteki</a></p>')
    pages['sitemap.xml']='<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+E(site['origin']+p)+'</loc></url>' for p in sitemap)+'</urlset>\n'
    pages['robots.txt']='User-agent: *\nAllow: /\nSitemap: '+site['origin']+'/sitemap.xml\n'
    preview = (output != 'public') if noindex is None else noindex
    if preview:
        pages = {name: value.replace('</head>', '<meta name="robots" content="noindex,nofollow"></head>') if name.endswith('.html') else value for name,value in pages.items()}
    for path in (ROOT/'web/assets').rglob('*'):
        if path.is_file():
            safe=local_file(ROOT,str(path.relative_to(ROOT))); assets['assets/'+str(path.relative_to(ROOT/'web/assets'))]=safe.read_bytes()
    target.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.library-',dir=target.parent))
    backup=target.with_name(target.name+'.previous')
    try:
        for name,value in {**pages,**assets}.items():
            path=stage/name; path.parent.mkdir(parents=True,exist_ok=True)
            if isinstance(value,str): path.write_text(value,encoding='utf-8')
            else: path.write_bytes(value)
        from validate import validate_site
        validate_site(stage)
        require(not backup.exists() and not backup.is_symlink(),f'Zachowana kopia po przerwanym generowaniu: {backup}')
        if target.exists(): target.rename(backup)
        try: stage.rename(target)
        except BaseException:
            if backup.exists(): backup.rename(target)
            raise
        if backup.exists(): shutil.rmtree(backup)
    finally:
        if stage.exists(): shutil.rmtree(stage)
    return target


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    gen=sub.add_parser('generate'); gen.add_argument('--catalog',default='catalog/library.json'); gen.add_argument('--output',default='public')
    imp=sub.add_parser('import-epub'); imp.add_argument('--input',required=True); imp.add_argument('--slug',required=True)
    args=parser.parse_args()
    if args.command=='generate':
        print('Gotowa witryna:',generate(args.catalog,args.output))
    else:
        require(SLUG.fullmatch(args.slug),'Nieprawidłowy slug')
        from epub import convert
        output=ROOT/'private/staging'/args.slug
        require(not any(p.is_symlink() for p in [output,*output.parents]),'Symlink staging')
        report=convert(args.input,output)
        print('Import do:',output,'\nDokumenty spine:',report['spineDocuments'],'Ostrzeżenia:',len(report['warnings']))

if __name__=='__main__':
    try: main()
    except (ValueError, KeyError, OSError, ET.ParseError, json.JSONDecodeError, BadZipFile, UnicodeDecodeError) as error:
        raise SystemExit('Błąd publikacji: '+str(error))
