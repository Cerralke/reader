import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,cp,readFile,writeFile,rm,readdir,symlink} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {unzipSync,strFromU8} from 'fflate';
import {build,loadBook,configFrom} from '../lib/index.js';
const example=new URL('../example/',import.meta.url);
async function fixture(t){const root=await mkdtemp(path.join(os.tmpdir(),'reader-test-'));t.after(()=>rm(root,{recursive:true,force:true}));await cp(example,root,{recursive:true,filter:p=>!p.includes('/dist')});return root;}
async function config(root,change){const p=path.join(root,'book.yaml');await writeFile(p,change(await readFile(p,'utf8')));}
const text=(archive,p)=>strFromU8(archive[p]);
test('configuration validates fields, ordering, output and base path',()=>{
 for(const input of ['[]','title: hi','title: hi\nauthor: a\nlanguage: pl\nchapters: []','title: hi\nauthor: a\nlanguage: pl\nchapters: [a.md,a.md]','title: hi\nauthor: a\nlanguage: pl\nchapters: [a.md]\noutput: {epub: yes}','title: hi\nauthor: a\nlanguage: pl\nchapters: [a.md]\nbasePath: https://example.com'])assert.throws(()=>configFrom(input));
 const c=configFrom('title: Żółć\nauthor: A\nlanguage: pl\nchapters: [b.md,a.md]\nbasePath: /book');assert.deepEqual(c.chapters,['b.md','a.md']);assert.equal(c.basePath,'/book/');assert.equal(c.output.epub,true);
});
test('shared model preserves explicit order, Unicode and prose semantics',async t=>{const b=await loadBook(await fixture(t));assert.deepEqual(b.chapters.map(c=>c.title),['Początek światła','Na drugiej stronie']);assert.match(b.chapters[0].html,/<strong>ciszę<\/strong>/);assert.match(b.chapters[0].html,/<blockquote>/);assert.match(b.chapters[0].html,/<h2>Otwarta strona/);assert.match(b.chapters[0].html,/Łąka/);assert.match(b.chapters[0].html,/<hr \/>/);});
test('end-to-end: HTML, chapter navigation, all internal links, sitemap and assets',async t=>{
 const {directory,book}=await build(await fixture(t));const home=await readFile(path.join(directory,'index.html'),'utf8');assert.match(home,/lang="pl"/);assert.doesNotMatch(home,/Pobierz EPUB|download=/);assert.match(home,/<main id="main" class="cover-page"><img class="cover"/);assert.doesNotMatch(home,/<article|book-opening|Przykładowa Autorka/);assert.doesNotMatch(home,/<script|resume-reading|preferences|data-reader-/);await assert.rejects(readdir(path.join(directory,'downloads')));
 const first=await readFile(path.join(directory,'chapters',book.chapters[0].id+'.html'),'utf8');assert.match(first,/rel="next"/);assert.match(first,/rel="prev" href="\/example-book\/index.html"/);
 const last=await readFile(path.join(directory,'chapters',book.chapters[1].id+'.html'),'utf8');assert.match(last,/rel="prev"/);assert.doesNotMatch(last,/rel="next"/);
 const files=['index.html',...book.chapters.map(ch=>'chapters/'+ch.id+'.html')];for(const file of files){const html=await readFile(path.join(directory,file),'utf8');assert.match(html,/<main id="main"(?: class="cover-page")?>/);for(const [,ref] of html.matchAll(/(?:src|href)="([^"]+)"/g)){if(ref.startsWith('#')||/^https?:/.test(ref))continue;const p=ref.startsWith(book.config.basePath)?path.join(directory,ref.slice(book.config.basePath.length)):path.resolve(directory,path.dirname(file),ref);assert.ok((await readFile(p)).length,`${file}: ${ref}`);}}
 assert.deepEqual(await readFile(path.join(directory,'assets/cover.png')),book.assets.get('assets/cover.png'));assert.match(await readFile(path.join(directory,'sitemap.xml'),'utf8'),/https:\/\/example.com\/example-book\/chapters\//);
});
test('EPUB ZIP mimetype, metadata, ordered spine, navigation, images and content',async t=>{
 const {epubFile,book}=await build(await fixture(t));const data=await readFile(epubFile);assert.equal(data.readUInt32LE(0),0x04034b50);assert.equal(data.readUInt16LE(8),0);assert.equal(data.subarray(30,38).toString(),'mimetype');const zip=unzipSync(data);assert.equal(text(zip,'mimetype'),'application/epub+zip');assert.match(text(zip,'META-INF/container.xml'),/EPUB\/package.opf/);const opf=text(zip,'EPUB/package.opf');assert.match(opf,/version="3.0"/);assert.match(opf,/<dc:language>pl/);assert.match(opf,/Światło między stronami/);assert.match(opf,/cover-image/);assert.match(opf,/urn:sha256:/);assert.ok(opf.indexOf(`<itemref idref="${book.chapters[0].id}"`)<opf.indexOf(`<itemref idref="${book.chapters[1].id}"`));const nav=text(zip,'EPUB/nav.xhtml');assert.ok(nav.indexOf(book.chapters[0].id)<nav.indexOf(book.chapters[1].id));assert.ok(zip['EPUB/assets/cover.png']);const ch=text(zip,`EPUB/chapters/${book.chapters[0].id}.xhtml`);assert.match(ch,/Łąka/);assert.match(ch,/\.xhtml"/);assert.doesNotMatch(ch,/<script|preferences|localStorage/);
});
test('format overrides, disabled EPUB and clean repeat builds remove stale download',async t=>{
 const root=await fixture(t);let r=await build(root);await config(root,s=>s.replace('epub: true','epub: false'));r=await build(root);assert.equal(r.epub,false);assert.doesNotMatch(await readFile(path.join(r.directory,'index.html'),'utf8'),/download=/);await assert.rejects(readFile(path.join(r.directory,'downloads',r.book.slug+'.epub')));
 r=await build(root,{format:'epub'});assert.equal(r.html,false);assert.deepEqual(await readdir(r.directory),[]);assert.ok(await readFile(r.epubFile));r=await build(root,{format:'all'});assert.equal(r.epub,true);r=await build(root,{format:'html'});assert.equal(r.epub,false);
});
test('missing chapter and malformed frontmatter report useful errors',async t=>{const root=await fixture(t);await rm(path.join(root,'chapters/001.md'));await assert.rejects(build(root),/Missing file: chapters\/001.md/);await writeFile(path.join(root,'chapters/001.md'),'---\ntitle: [oops');await assert.rejects(build(root),/Unclosed frontmatter/);});
test('untrusted raw HTML, JavaScript and attribute injection cannot execute',async t=>{const root=await fixture(t);await writeFile(path.join(root,'chapters/001.md'),'# Safe\n<script>alert(1)</script>\n\n[x](javascript:alert(1))\n\n![" onerror="alert(1)](../assets/cover.png)');const r=await build(root);const ch=await readFile(path.join(r.directory,'chapters',r.book.chapters[1].id+'.html'),'utf8');assert.doesNotMatch(ch,/<script>alert|href="javascript:|\sonerror="/);assert.match(ch,/&lt;script&gt;/);});
test('rejects traversal, symlink escape, remote images and unknown chapter links',async t=>{
 const root=await fixture(t);await writeFile(path.join(root,'chapters/001.md'),'![remote](https://example.com/a.png)');await assert.rejects(build(root),/Remote images/);await writeFile(path.join(root,'chapters/001.md'),'[missing](missing.md)');await assert.rejects(build(root),/Unknown chapter link/);await writeFile(path.join(root,'chapters/001.md'),'![escape](../../outside.png)');await assert.rejects(build(root),/Unsupported image/);await config(root,s=>s.replace('chapters/001.md','../outside.md'));await assert.rejects(build(root),/escapes book directory/);
 await config(root,s=>s.replace('../outside.md','chapters/001.md'));await rm(path.join(root,'chapters/001.md'));await symlink('/etc/hosts',path.join(root,'chapters/001.md'));await assert.rejects(build(root),/escapes book directory/);
});
test('failed build preserves last successful publication',async t=>{const root=await fixture(t);const r=await build(root);const old=await readFile(path.join(r.directory,'index.html'));await rm(path.join(root,'assets/cover.png'));await assert.rejects(build(root),/Missing file/);assert.deepEqual(await readFile(path.join(r.directory,'index.html')),old);});
test('English localization, root path and portable sitemap fallback',async t=>{const root=await fixture(t);await config(root,s=>s.replace('language: pl','language: en').replace('basePath: /example-book/','basePath: /').replace('siteUrl: https://example.com',''));const r=await build(root);const home=await readFile(path.join(r.directory,'index.html'),'utf8');assert.doesNotMatch(home,/Download EPUB|download=/);assert.match(home,/Table of contents/);assert.match(home,/<main id="main" class="cover-page"><img class="cover"/);assert.doesNotMatch(home,/<article|book-opening|Przykładowa Autorka/);assert.match(home,/href="\/chapters\//);assert.match(await readFile(path.join(r.directory,'sitemap.txt'),'utf8'),/^\/index.html/);});

test('rebuild removes previously published EPUB files from the website',async t=>{
 const root=await fixture(t);const r=await build(root);const {mkdir}=await import('node:fs/promises');await mkdir(path.join(r.directory,'downloads'));await writeFile(path.join(r.directory,'downloads/old.epub'),'old');await build(root);await assert.rejects(readdir(path.join(r.directory,'downloads')));assert.ok(await readFile(r.epubFile));
});
test('all bundled font files and licenses are published with relative, valid CSS URLs',async t=>{
 const root=await fixture(t);const {directory}=await build(root);const folder=path.join(directory,'assets/fonts');
 const css=await readFile(path.join(folder,'fonts.css'),'utf8');assert.doesNotMatch(css,/https?:/);
 const urls=[...css.matchAll(/url\(\.\/([^)]*)\)/g)].map(m=>m[1]);assert.equal(urls.length,2);
 for(const file of urls){const data=await readFile(path.join(folder,file));assert.equal(data.subarray(0,4).toString(),'wOF2');}
 assert.deepEqual((await readdir(folder)).sort(),['SourceSerif4Variable-Italic.ttf.woff2','SourceSerif4Variable-Roman.ttf.woff2','fonts.css','source-serif-4-LICENSE.txt'].sort());
 for(const font of ['source-serif-4'])assert.ok((await readFile(path.join(folder,font+'-LICENSE.txt'))).length>100);
});

test('downloadUrl validates the optional destination and rejects unsafe schemes',()=>{
 const base='title: Book\nauthor: Author\nlanguage: pl\nchapters: [a.md]\n';
 assert.equal(configFrom(base).downloadUrl,undefined);
 for(const url of ['https://ebooks.example.com/book?format=epub&lang=pl','http://localhost:8080/book'])assert.equal(configFrom(base+`downloadUrl: "${url}"\n`).downloadUrl,url);
 for(const value of ['true','123','null','[]','""','"/download"','"//example.com/book"','"javascript:alert(1)"','"data:text/html,test"','"file:///tmp/book"','"https://"','"https:example.com"','"https://user:secret@example.com/"'])assert.throws(()=>configFrom(base+`downloadUrl: ${value}\n`),/downloadUrl/);
});
test('configured download link is independent of EPUB, escaped, localized and book-specific',async t=>{
 const root=await fixture(t);const destination='https://ebooks.example.com/title?format=epub&lang=pl';
 await config(root,s=>s.replace('epub: true','epub: false')+`\ndownloadUrl: ${destination}\n`);
 let r=await build(root);let home=await readFile(path.join(r.directory,'index.html'),'utf8');
 assert.match(home,/<a id="book-buy" href="https:\/\/ebooks.example.com\/title\?format=epub&amp;lang=pl">Kup e-book<\/a>/);assert.doesNotMatch(home,/\sdownload(?:=|\s|>)/);assert.equal(r.epub,false);for(const ch of r.book.chapters){const html=await readFile(path.join(r.directory,'chapters',ch.id+'.html'),'utf8');assert.match(html,/<\/details><a id="book-buy"/);assert.doesNotMatch(html.match(/<nav class="menu-panel"[^>]*>[\s\S]*?<\/nav>/)[0],/book-buy/);assert.doesNotMatch(html,/<script|resume-reading|preferences/);assert.match(html,/href="https:\/\/ebooks.example.com\/title\?format=epub&amp;lang=pl"/);}await assert.rejects(readdir(path.join(r.directory,'downloads')));
 await config(root,s=>s.replace('language: pl','language: en').replace('/example-book/','/').replace(destination,'https://store.example.org/another-book'));
 r=await build(root,{format:'html'});home=await readFile(path.join(r.directory,'index.html'),'utf8');assert.match(home,/<a id="book-buy" href="https:\/\/store.example.org\/another-book">Buy e-book<\/a>/);
 await config(root,s=>s.replace(/\ndownloadUrl: .*\n/,'\n'));
 r=await build(root);home=await readFile(path.join(r.directory,'index.html'),'utf8');assert.doesNotMatch(home,/id="book-buy"/);
});

test('books without cover open the first chapter directly',async t=>{
 const root=await fixture(t);await config(root,s=>s.replace('cover: assets/cover.png\n',''));
 const {directory,book}=await build(root);const home=await readFile(path.join(directory,'index.html'),'utf8');
 assert.match(home,/<article><h1>Początek światła/);assert.doesNotMatch(home,/cover-page|book-opening/);
 const first=await readFile(path.join(directory,'chapters',book.chapters[0].id+'.html'),'utf8');assert.doesNotMatch(first,/rel="prev"/);
});
