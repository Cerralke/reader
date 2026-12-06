import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from common import ROOT
from epub import convert
from publish import generate
from validate import validate_site
from fixtures import epub

class ImportPipelineTest(unittest.TestCase):
    def test_import_publish_update_and_withdraw(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'catalog').mkdir()
            source=epub(root/'source.epub',{'OEBPS/first.xhtml':'<html><body><h1 id="end">Druga część</h1><img src="image.png" alt="Światło"/></body></html>','OEBPS/image.png':(ROOT/'example/assets/cover.png').read_bytes()})
            convert(source, root/'content/book')
            shutil.copy(ROOT/'example/assets/cover.png',root/'content/cover.png')
            data={'site':{'title':'Test','author':'Autor testowy','origin':'https://example.com','salesReady':False},'series':[],'books':[{'slug':'book','title':'Książka testowa','published':True,'language':'pl','seriesId':None,'volume':None,'cover':'content/cover.png','blurb':'Test','publication':{},'seo':{'description':'Test'},'online':{'enabled':True,'rightsConfirmed':True,'confirmedOn':'2026-12-04','body':'content/book/body.html'},'sales':[]}],'legal':[]}
            catalog=root/'catalog/library.json'
            catalog.write_text(json.dumps(data))
            output=generate(root=root); validate_site(output)
            html=(output/'book/czytaj/index.html').read_text()
            self.assertIn('Światło',html); self.assertIn('/assets/books/book/images/',html)
            self.assertEqual(len(list((output/'assets/books/book/images').glob('*.png'))),1)
            self.assertFalse(any(p.suffix=='.epub' for p in output.rglob('*')))
            data['books'][0]['online']['enabled']=False;catalog.write_text(json.dumps(data))
            generate(root=root);validate_site(output)
            self.assertFalse((output/'book/czytaj').exists())
            self.assertFalse((output/'assets/books/book/images').exists())
