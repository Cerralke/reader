#!/usr/bin/env python3
"""Validate public files, local links, Pages limits and catalog/output consistency."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import argparse
import re
import subprocess
import tempfile
import shutil
from common import ROOT, require

ALLOWED={'.html','.css','.js','.woff2','.txt','.xml','.png','.jpg','.jpeg','.gif','.webp'}
SECRET=re.compile(rb'(?:sk_live_|sk_test_|rk_live_|rk_test_)[A-Za-z0-9]{12,}|-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----')

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids=set(); self.refs=[]; self.h1=0
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        require(not any(k.startswith('on') for k in a),'Aktywny atrybut HTML')
        require(t not in {'iframe','form','input','object','embed'},'Niedozwolony element witryny')
        if a.get('id'):
            require(a['id'] not in self.ids,'Duplikat id: '+a['id']); self.ids.add(a['id'])
        if t=='h1': self.h1+=1
        for k in ['href','src']:
            if k in a: self.refs.append(a[k])
    handle_startendtag=handle_starttag

def files(root):
    return {str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()}

def validate_site(root):
    require(not Path(root).is_symlink(), 'Symlink katalogu witryny')
    root=Path(root).resolve()
    require(root.is_dir(),'Brak katalogu witryny')
    pages={}; refs=[]; count=0
    for p in root.rglob('*'):
        require(not p.is_symlink(),'Symlink w witrynie')
        if not p.is_file(): continue
        count+=1
        require(p.suffix.lower() in ALLOWED and not p.name.startswith('.'),'Niedozwolony plik publiczny: '+str(p))
        require(p.stat().st_size<=25*1024**2,'Plik przekracza 25 MiB')
        content=p.read_bytes(); require(not SECRET.search(content),'Sekret w publikowanym pliku')
        if p.suffix=='.html':
            parser=Page(); parser.feed(content.decode()); require(parser.h1==1,'Strona wymaga dokładnie jednego h1: '+str(p))
            pages[p]=parser
            refs.extend((p,r) for r in parser.refs)
        elif p.suffix=='.css':
            refs.extend((p,r.strip('"\'')) for r in re.findall(r'url\(([^)]+)\)',content.decode()))
        elif p.suffix=='.js':
            require(not re.search(rb'resume-reading|book-reader-progress|scrollTo|scrollRestoration|pagehide',content),'Kod postępu w witrynie')
    require(count<=20000,'Przekroczono 20 000 plików')
    require((root/'index.html').is_file() and (root/'404.html').is_file(),'Brak index/404')
    for source,ref in refs:
        u=urlsplit(ref)
        if u.scheme:
            require(u.scheme in {'https','http','mailto'},'Niebezpieczny URL'); continue
        require(not u.netloc and '\\' not in ref,'Nieprawidłowy URL lokalny')
        target=(root/unquote(u.path).lstrip('/') if u.path.startswith('/') else source.parent/unquote(u.path)) if u.path else source
        require(target.resolve().is_relative_to(root),'Link poza witryną')
        if target.is_dir(): target=target/'index.html'
        require(target.is_file(),f'Brak celu {ref} w {source.relative_to(root)}')
        if u.fragment:
            require(target in pages and unquote(u.fragment) in pages[target].ids, f'Brak kotwicy {ref}')
    return count

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog',default='catalog/library.json'); parser.add_argument('--output',default='public')
    parser.add_argument('--no-freshness',action='store_true',help='Tylko kontrola plików, bez porównania z generatorem')
    args=parser.parse_args()
    from publish import load_catalog,generate
    load_catalog(args.catalog)
    count=validate_site(ROOT/args.output)
    tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().split('\0')
    require(not any(p.lower().endswith('.epub') or p.startswith(('private/','orders/','order-logs/')) or Path(p).name.startswith('.env') for p in tracked if p),'Prywatny plik w indeksie Git')
    if not args.no_freshness:
        parent=ROOT/'private'; parent.mkdir(exist_ok=True)
        temp=Path(tempfile.mkdtemp(prefix='verify-',dir=parent))
        try:
            result=generate(args.catalog,str((temp/'site').relative_to(ROOT)), noindex=args.output != 'public')
            require(files(result)==files(ROOT/args.output),'Wynik nieaktualny: uruchom tools/publish.py generate')
        finally: shutil.rmtree(temp)
    print(f'OK: {count} plików, linki, prywatność, limity i zgodność danych.')

if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,OSError) as error: raise SystemExit('Błąd walidacji: '+str(error))
