import {test} from 'node:test';
import assert from 'node:assert/strict';
import {chromium} from 'playwright-core';
import {createRequire} from 'node:module';
import {mkdtemp,cp,rm,appendFile,mkdir} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {dev} from '../lib/dev.js';
const require=createRequire(import.meta.url);
async function fixture(t){
 const root=await mkdtemp(path.join(os.tmpdir(),'reader-browser-'));
 await cp(new URL('../example/',import.meta.url),root,{recursive:true,filter:p=>!p.includes('/dist')});
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',args:['--no-sandbox']});
 t.after(async()=>{await browser.close();await rm(root,{recursive:true,force:true})});
 return {root,browser};
}
async function accessibility(page){
 await page.addScriptTag({path:require.resolve('axe-core/axe.min.js')});
 const violations=await page.evaluate(async()=>(await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21aa','wcag22aa']}})).violations);
 assert.deepEqual(violations.map(v=>v.id),[]);
}
test('sample: fixed light typography, no reader scripts or storage, mobile navigation and rebuild',async t=>{
 const {root,browser}=await fixture(t);const running=await dev(root,0);t.after(()=>running.close());
 const origin=`http://127.0.0.1:${running.server.address().port}`;
 const context=await browser.newContext({viewport:{width:375,height:812},colorScheme:'dark'});
 // Old settings must have no effect; any new use of storage fails the check.
 await context.addInitScript(()=>{
  localStorage.setItem('book-reader-preferences',JSON.stringify({font:'pt-mono',theme:'dark',size:'large'}));
  for(const name of ['localStorage','sessionStorage'])Object.defineProperty(window,name,{get(){throw Error('Reader used storage')}});
 });
 const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.goto(origin+'/example-book/');
 assert.equal(await page.locator('script,select,#preferences,#resume-reading').count(),0);
 const style=await page.locator('main').evaluate(el=>({font:getComputedStyle(el).fontFamily,leading:parseFloat(getComputedStyle(el).lineHeight)/parseFloat(getComputedStyle(el).fontSize),bg:getComputedStyle(el).backgroundColor,shell:getComputedStyle(document.documentElement).backgroundColor}));
 assert.ok(style.font.includes('Source Serif 4'));assert.ok(style.leading>=1.8);assert.equal(style.bg,'rgb(250, 249, 246)');assert.equal(style.shell,'rgb(11, 11, 13)');
 await page.emulateMedia({colorScheme:'light'});assert.equal(await page.locator('html').evaluate(el=>getComputedStyle(el).backgroundColor),style.shell);
 assert.ok((await page.evaluate(()=>document.fonts.load('400 16px "Source Serif 4"','Zażółć gęślą jaźń'))).length);
 assert.equal(await page.locator('article,.book-opening,.author,.book-title').count(),0);assert.ok(await page.locator('main > .cover').isVisible());
 assert.equal(await page.locator('a[download],a[href$=".epub"]').count(),0);
 assert.equal((await fetch(origin+'/example-book/downloads/swiatlo-miedzy-stronami.epub')).status,404);
 await accessibility(page);await page.locator('#reader-menu summary').click();await accessibility(page);
 await page.locator('.toc a').nth(2).click();assert.equal(await page.locator('h1').textContent(),'Na drugiej stronie');
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));assert.deepEqual(errors,[]);
 // The complete reading flow also works with JavaScript disabled.
 const nojs=await browser.newContext({javaScriptEnabled:false,viewport:{width:320,height:640}});const reader=await nojs.newPage();
 await reader.goto(origin+'/example-book/');await reader.getByRole('link',{name:'Następna strona',exact:false}).click();assert.equal(await reader.locator('h1').textContent(),'Początek światła');await reader.getByRole('link',{name:'Następny rozdział',exact:false}).click();
 assert.equal(await reader.locator('h1').textContent(),'Na drugiej stronie');
 await reader.getByRole('link',{name:'Poprzedni rozdział',exact:false}).click();assert.equal(await reader.locator('h1').textContent(),'Początek światła');
 await reader.getByRole('link',{name:'Poprzednia strona',exact:false}).click();assert.ok(await reader.locator('main > .cover').isVisible());await reader.locator('#reader-menu summary').click();assert.ok(await reader.locator('.toc a').first().isVisible());
 await appendFile(path.join(root,'chapters/001.md'),'\n\nAutomatyczna aktualizacja.\n');
 const book=await (await import('../lib/index.js')).loadBook(root);let rebuilt=false;
 for(let i=0;i<40;i++){const response=await fetch(origin+'/example-book/chapters/'+book.chapters[1].id+'.html');if((await response.text()).includes('Automatyczna aktualizacja.')){rebuilt=true;break;}await new Promise(r=>setTimeout(r,100));}
 assert.equal(rebuilt,true);assert.equal((await fetch(origin+'/example-book/%2e%2e/%2e%2e/book.yaml')).status,404);
});
test('centered table of contents and separate purchase button work without JavaScript',async t=>{
 const {root,browser}=await fixture(t);const destination='https://ebooks.example.test/book?format=epub&lang=pl';
 await appendFile(path.join(root,'book.yaml'),'\ndownloadUrl: '+destination+'\n');
 const running=await dev(root,0);t.after(()=>running.close());const origin=`http://127.0.0.1:${running.server.address().port}`;
 const context=await browser.newContext({javaScriptEnabled:false,viewport:{width:320,height:640}});
 let requests=0;await context.route('https://ebooks.example.test/**',async route=>{requests++;await route.fulfill({contentType:'text/html',body:'<!doctype html><title>Ebook destination</title><h1>Ebook destination</h1>'})});
 const page=await context.newPage();let downloads=0;page.on('download',()=>downloads++);
 await page.goto(origin+'/example-book/');
 const link=page.getByRole('link',{name:'Kup e-book',exact:true});assert.ok(await link.isVisible());
 await page.locator('#reader-menu summary').click();assert.ok(await link.isVisible());
 assert.equal(await page.locator('.menu-panel #book-buy').count(),0);assert.equal(await page.locator('#reader-menu summary').textContent(),'Spis treści');
 const checkLayout=async()=>{const title=await page.locator('.book-name').boundingBox();const toc=await page.locator('#reader-menu summary').boundingBox();const buy=await link.boundingBox();const header=await page.locator('header').boundingBox();assert.ok(Math.abs(toc.x+toc.width/2-(header.x+header.width/2))<2,'contents centered in header');if(page.viewportSize().width<=640){assert.ok(title.x+title.width<=buy.x,'title and purchase share the top row without overlap');assert.ok(title.y<buy.y+buy.height&&buy.y<title.y+title.height,'title and purchase are on the same row');assert.ok(toc.y>=Math.max(title.y+title.height,buy.y+buy.height),'contents below title and purchase');assert.ok(Math.abs(toc.width-header.width)<2,'contents spans the full header width');}else{assert.ok(toc.x+toc.width<=buy.x,'contents and purchase do not overlap');assert.ok(title.x<toc.x&&buy.x>toc.x,'title, contents, purchase order');}};await checkLayout();await page.setViewportSize({width:375,height:812});await checkLayout();await page.setViewportSize({width:320,height:640});
 assert.equal(await link.getAttribute('href'),destination);assert.equal(await link.getAttribute('download'),null);assert.equal(requests,0);
 assert.equal(await page.locator('article,.book-opening').count(),0);assert.ok(await page.locator('main > .cover').isVisible());
 if(process.env.READER_SCREENSHOT_DIR){
  await mkdir(process.env.READER_SCREENSHOT_DIR,{recursive:true});
  await page.screenshot({path:path.join(process.env.READER_SCREENSHOT_DIR,'mobile-menu.png')});
  await page.locator('#reader-menu summary').click();await page.screenshot({path:path.join(process.env.READER_SCREENSHOT_DIR,'mobile-cover.png')});
  await page.setViewportSize({width:1280,height:900});await checkLayout();await page.locator('#reader-menu summary').click();
  await page.screenshot({path:path.join(process.env.READER_SCREENSHOT_DIR,'desktop-menu.png')});await page.locator('#reader-menu summary').click();await page.screenshot({path:path.join(process.env.READER_SCREENSHOT_DIR,'desktop-cover.png')});
  await page.setViewportSize({width:320,height:640});
 }
 if(await page.locator('#reader-menu').getAttribute('open')!==null)await page.locator('#reader-menu summary').click();
 await page.getByRole('link',{name:'Następna strona',exact:false}).click();assert.equal(await page.locator('h1').textContent(),'Początek światła');
 if(process.env.READER_SCREENSHOT_DIR){await page.screenshot({path:path.join(process.env.READER_SCREENSHOT_DIR,'mobile-reading.png')});await page.setViewportSize({width:1280,height:900});await page.screenshot({path:path.join(process.env.READER_SCREENSHOT_DIR,'desktop-reading.png')});await page.setViewportSize({width:320,height:640});}
 await page.evaluate(()=>scrollTo(0,document.body.scrollHeight));await page.locator('#reader-menu summary').click();
 const rect=await link.boundingBox();assert.ok(rect.y>=0&&rect.y+rect.height<=640,'purchase button remains visible after scrolling');
 assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
 await link.click();await page.waitForURL(destination);assert.equal(await page.title(),'Ebook destination');assert.equal(requests,1);assert.equal(downloads,0);
});
