import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from common import ROOT, fragment
from epub import convert
from publish import generate, load_catalog
from validate import validate_site, files
from fixtures import epub

class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        (self.root/'catalog').mkdir()
        (self.root/'content').mkdir()
        shutil.copy(ROOT/'example/assets/cover.png',self.root/'content/cover.png')
        body='<section id="chapter-1"><h2>Pierwszy rozdział</h2><p>Żółć <em>tekst</em>.</p></section>'
        (self.root/'content/body.html').write_text(body)
        def book(slug,series=None):
            return {'slug':slug,'published':True,'title':'Tytuł '+slug,'language':'pl','seriesId':series,'volume':1 if series else None,'cover':'content/cover.png','blurb':'Blurb '+slug,'publication':{'year':2026},'seo':{'description':'Opis '+slug},'online':{'enabled':True,'rightsConfirmed':True,'confirmedOn':'2026-12-04','body':'content/body.html'},'sales':[]}
        self.data={'site':{'title':'Biblioteka testowa','author':'Autorka testowa','origin':'https://example.com','salesReady':False},'series':[{'id':'cykl','name':'Cykl testowy'}],'books':[book('pierwsza','cykl'),book('druga')],'legal':[]}
        self.save()
    def save(self):
        (self.root/'catalog/library.json').write_text(json.dumps(self.data))
    def build(self):
        self.save(); return generate(root=self.root)
    def test_catalog_cards_reader_metadata_and_repeatability(self):
        output=self.build(); self.assertGreater(validate_site(output),15)
        home=(output/'index.html').read_text(); card=(output/'pierwsza/index.html').read_text(); reader=(output/'pierwsza/czytaj/index.html').read_text()
        self.assertIn('Cykl testowy',home); self.assertIn('Poza cyklami',home)
        self.assertIn('Czytaj za darmo online',card); self.assertIn('og:image',card)
        self.assertIn('https://example.com/pierwsza/',card)
        self.assertIn('href="#chapter-1"',reader); self.assertIn('<em>tekst</em>',reader)
        self.assertNotIn('Kontynuuj',reader); self.assertNotIn('Kup EPUB',reader)
        before=files(output); self.build(); self.assertEqual(before,files(output))
    def test_metadata_updates_every_view_and_stale_reader_removed(self):
        output=self.build(); self.data['books'][0]['title']='Zmieniony tytuł'; self.build()
        for path in ['index.html','pierwsza/index.html','pierwsza/czytaj/index.html']:
            self.assertIn('Zmieniony tytuł',(output/path).read_text())
        self.data['books'][0]['online']['enabled']=False; self.build()
        self.assertFalse((output/'pierwsza/czytaj').exists())
    def test_rights_and_failed_generation_preserves_previous(self):
        output=self.build(); before=files(output)
        self.data['books'][0]['online']['rightsConfirmed']=False
        with self.assertRaisesRegex(ValueError,'praw'): self.build()
        self.assertEqual(before,files(output))
    def test_sales_gates_prices_and_external_channels(self):
        b=self.data['books'][0]
        b['sales']=[{'kind':'epub','provider':'stripe','url':'https://buy.stripe.com/test_example','label':'Kup','priceMinor':1990,'currency':'PLN','enabled':True,'complianceConfirmed':True},{'kind':'paper','provider':'empik','url':'https://example.com/offer','label':'Wydanie papierowe','enabled':True,'complianceConfirmed':True}]
        output=self.build(); self.assertNotIn('Kup EPUB',(output/'pierwsza/index.html').read_text())
        self.data['site']['salesReady']=True
        with self.assertRaisesRegex(ValueError,'prawnych'): self.build()
        for slug in ['regulamin','prywatnosc','dostawa-i-reklamacje']:
            self.data['legal'].append({'slug':slug,'title':slug,'body':'content/legal.html','approved':True})
        (self.root/'content/legal.html').write_text('<p>Warunki testowe.</p>')
        output=self.build(); card=(output/'pierwsza/index.html').read_text()
        self.assertIn('Kup EPUB — 19,90 zł',card); self.assertIn('Wydanie papierowe',card)
        b['sales'][0]['complianceConfirmed']=False; self.build()
        self.assertNotIn('Kup EPUB',(output/'pierwsza/index.html').read_text())
        self.assertIn('Wydanie papierowe',(output/'pierwsza/index.html').read_text())
    def test_unsafe_body_link_secret_and_symlink(self):
        for text in ['<script>x()</script>','<p onclick="x()">x</p>','<a href="javascript:alert(1)">x</a>','<img src="https://example.com/a.png" alt="a"/>']:
            with self.assertRaises(ValueError): fragment(text)
        output=self.build(); (output/'private.epub').write_bytes(b'x')
        with self.assertRaisesRegex(ValueError,'plik'):validate_site(output)
        (output/'private.epub').unlink(); (output/'secret.txt').write_text('sk_live_1234567890abcdefgh')
        with self.assertRaisesRegex(ValueError,'Sekret'):validate_site(output)
        (output/'secret.txt').unlink(); (output/'escape.txt').symlink_to('/etc/hosts')
        with self.assertRaisesRegex(ValueError,'Symlink'):validate_site(output)
    def test_broken_anchor_duplicate_slug_and_hostile_output(self):
        output=self.build(); (output/'pierwsza/index.html').write_text('<h1>x</h1><a href="/druga/#missing">link</a>')
        with self.assertRaisesRegex(ValueError,'kotwicy'):validate_site(output)
        self.data['books'][1]['slug']='pierwsza'
        with self.assertRaisesRegex(ValueError,'slug'):self.build()
        with self.assertRaisesRegex(ValueError,'Wyjście'):generate(output='content',root=self.root)

class EpubTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup); self.root=Path(self.temp.name)
    def test_spine_formatting_fragments_and_css(self):
        report=convert(epub(self.root/'input.epub'),self.root/'import')
        text=(self.root/'import/body.html').read_text()
        self.assertEqual(report['spineDocuments'],2); self.assertEqual(report['omittedSpineDocuments'],0)
        self.assertLess(text.index('Początek światła'),text.index('Na drugiej stronie'))
        self.assertIn('<em>Kursywa</em>',text); self.assertIn('<strong>pogrubienie</strong>',text)
        self.assertIn('<hr />',text); self.assertIn('<em>Przez klasę.</em>',text)
        self.assertIn('Treść przypisu',text); fragment(text)
        self.assertNotIn('.xhtml',text)
    def test_epub2_ncx(self):
        report=convert(epub(self.root/'input.epub',{'OEBPS/nav.xhtml':'<html><body/></html>'},version=2),self.root/'import')
        self.assertEqual(report['chapters'][0]['title'],'Pierwszy tekst NCX')
    def test_images(self):
        report=convert(epub(self.root/'input.epub',{'OEBPS/first.xhtml':'<html><body><h1 id="end">Obraz</h1><img src="pic.png" alt="Ilustracja"/></body></html>','OEBPS/pic.png':(ROOT/'example/assets/cover.png').read_bytes()}),self.root/'import')
        self.assertEqual(report['images'],1); self.assertEqual(len(list((self.root/'import/images').glob('*.png'))),1)
    def test_rejected_archives_never_publish_partial_text(self):
        cases=[{'../escape':'x'}, {'META-INF/encryption.xml':'<encryption/>'}, {'OEBPS/first.xhtml':'<!DOCTYPE html><html/>'}, {'OEBPS/first.xhtml': '<!DOCTYPE html [<!ENTITY x "boom">]><html><body>&x;</body></html>'.encode('utf-16')}, {'OEBPS/first.xhtml':'<html><body><script>x()</script></body></html>'}, {'OEBPS/first.xhtml':'<html><body><a href="missing.xhtml">Missing</a></body></html>'}, {'OEBPS/style.css':'.ital {display:none}'}, {'OEBPS/first.xhtml':'<html><body><p class="unknown">x</p></body></html>'}]
        for index,changes in enumerate(cases):
            with self.subTest(changes=changes):
                output=self.root/f'out{index}'
                with self.assertRaises(ValueError):convert(epub(self.root/'input.epub',changes),output)
                self.assertFalse(output.exists())
    def test_symlink_duplicate_and_compression_bomb(self):
        from zipfile import ZipInfo,ZIP_DEFLATED
        for kind in ['symlink','duplicate','bomb']:
            path=epub(self.root/'input.epub')
            with ZipFile(path,'a') as z:
                if kind=='symlink':
                    info=ZipInfo('link');info.external_attr=0o120777<<16;z.writestr(info,'/etc/hosts')
                elif kind=='duplicate':
                    import warnings
                    with warnings.catch_warnings():
                        warnings.simplefilter('ignore'); z.writestr('mimetype','application/epub+zip')
                else:z.writestr('bomb',b'0'*1000000,compress_type=ZIP_DEFLATED)
            with self.subTest(kind=kind),self.assertRaises(ValueError):convert(path,self.root/kind)

if __name__=='__main__':unittest.main()
