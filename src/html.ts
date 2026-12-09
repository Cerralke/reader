import {escape as e,type Book} from './content.js';
import {css,translations} from './reader.js';
export function renderWebsite(book:Book):Map<string,string>{
 const {config:c,chapters}=book;const base=c.basePath;const t=translations[c.language.split('-')[0] as keyof typeof translations]??translations.en;
 const url=(p:string)=>e(base+p);const chapterUrl=(i:number)=>url('chapters/'+chapters[i]!.id+'.html');
 const contents=`<details id="reader-menu"><summary>${t.home}</summary><nav class="menu-panel" aria-label="${t.home}"><ol class="toc">${c.cover?`<li><a href="${url('index.html')}">${t.cover}</a></li>`:''}${chapters.map((ch,i)=>`<li><a href="${chapterUrl(i)}">${e(ch.title)}</a></li>`).join('')}</ol></nav></details>`;
 function page(title:string,body:string,footer:string,coverPage=false){return `<!doctype html>\n<html lang="${e(c.language)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${e(title)} — ${e(c.title)}</title><meta name="description" content="${e(c.description??c.title)}"><link rel="stylesheet" href="${url('assets/fonts/fonts.css')}"><link rel="stylesheet" href="${url('assets/reader.css')}"></head><body><a class="skip" href="#main">${t.skip}</a><header><a class="book-name" href="${url('index.html')}">${e(c.title)}</a>${contents}${c.downloadUrl?`<a id="book-buy" href="${e(c.downloadUrl)}">${t.buy}</a>`:''}</header><main id="main"${coverPage?' class="cover-page"':''}>${body}</main><footer>${footer}</footer></body></html>`;}
 const files=new Map<string,string>([['assets/reader.css',css]]);
 function article(i:number){const ch=chapters[i]!;return `<article><h1>${e(ch.title)}</h1>${ch.html.replace(/href="([^"/]+)\.xhtml"/g,(_,id:string)=>`href="${url('chapters/'+id+'.html')}"`).replace(/src="\.\.\/assets\/([^"]+)"/g,(_,asset:string)=>`src="${url('assets/'+asset)}"`)}</article>`;}
 function navigation(i:number){return `<nav aria-label="${t.home}">${i?`<a rel="prev" href="${chapterUrl(i-1)}">← ${t.previous}</a>`:c.cover?`<a rel="prev" href="${url('index.html')}">← ${t.previousPage}</a>`:''}${i<chapters.length-1?`<a rel="next" href="${chapterUrl(i+1)}">${t.next} →</a>`:''}</nav>`;}
 if(c.cover)files.set('index.html',page(c.title,`<img class="cover" src="${url(c.cover)}" alt="${t.cover}: ${e(c.title)}">`,`<nav aria-label="${t.home}"><a rel="next" href="${chapterUrl(0)}">${t.nextPage} →</a></nav>`,true));
 else files.set('index.html',page(c.title,article(0),navigation(0)));
 chapters.forEach((ch,i)=>files.set(`chapters/${ch.id}.html`,page(ch.title,article(i),navigation(i))));
 const locations=['index.html',...chapters.map(ch=>'chapters/'+ch.id+'.html')];
 // Without a deployment origin, use a portable text sitemap instead of invalid relative XML locs.
 if(c.siteUrl)files.set('sitemap.xml',`<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${locations.map(p=>`<url><loc>${e(new URL(c.basePath+p,c.siteUrl).href)}</loc></url>`).join('')}</urlset>`);
 else files.set('sitemap.txt',locations.map(p=>c.basePath+p).join('\n')+'\n');
 return files;
}
