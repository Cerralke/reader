"""Synthetic EPUB fixture assembled at test time; no EPUB committed to Git."""
from zipfile import ZipFile, ZIP_DEFLATED

def epub(path, overrides=None, version=3):
    files={
      'mimetype':'application/epub+zip',
      'META-INF/container.xml':'<container><rootfiles><rootfile full-path="OEBPS/package.opf"/></rootfiles></container>',
      'OEBPS/package.opf':f'''<package version="{version}.0"><metadata/><manifest>
        <item id="one" href="second.xhtml" media-type="application/xhtml+xml"/>
        <item id="two" href="first.xhtml" media-type="application/xhtml+xml"/>
        <item id="css" href="style.css" media-type="text/css"/>
        <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
        <item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>
        </manifest><spine toc="ncx"><itemref idref="one"/><itemref idref="two"/></spine></package>''',
      'OEBPS/second.xhtml': '<html><body><h1 id="start">Początek światła</h1><p>Żółta łąka. <em>Kursywa</em> i <strong>pogrubienie</strong>.</p><hr/><p class="ital">Przez klasę.</p><a href="first.xhtml#end">Dalej</a><a href="#note">Przypis</a><aside id="note">Treść przypisu</aside></body></html>',
      'OEBPS/first.xhtml':'<html><body><h1 id="end">Na drugiej stronie</h1><p>Cała druga część.</p><a href="second.xhtml#start">Powrót</a></body></html>',
      'OEBPS/style.css':'.ital {font-style: italic;}',
      'OEBPS/nav.xhtml':'<html xmlns:epub="http://www.idpf.org/2007/ops"><body><nav epub:type="toc"><ol><li><a href="second.xhtml">Pierwszy tekst</a></li><li><a href="first.xhtml#end">Drugi tekst</a></li></ol></nav></body></html>',
      'OEBPS/toc.ncx':'<ncx><navMap><navPoint><navLabel><text>Pierwszy tekst NCX</text></navLabel><content src="second.xhtml"/></navPoint></navMap></ncx>'
    }
    files.update(overrides or {})
    with ZipFile(path,'w',compression=ZIP_DEFLATED) as z:
        for name,value in files.items(): z.writestr(name,value)
    return path
