import { copyFile, mkdir, writeFile } from 'node:fs/promises';
import { escape } from '../lib/content.js';

const groups = [
  {
    name: 'Poza serią',
    books: [
      {
        title: 'Pieśń węży',
        goodreads: 'https://www.goodreads.com/book/show/48739917-pie-w-y',
        links: {
          ebook: 'https://inanna.pl/ksiazka/piesn-wezy',
          print: 'https://inanna.pl/ksiazka/piesn-wezy',
        },
      },
    ],
  },
  {
    name: 'Drapieżcy Bezkresu',
    startedOn: '2026-04-21',
    books: [
      {
        title: 'Drapieżcy Bezkresu',
        goodreads: 'https://www.goodreads.com/book/show/257385231-drapie-cy-bezkresu',
        links: {
          ebook: 'https://sagapl.publica.la/library/search/drapie%C5%BCcy%20bezkresu',
        },
      },
    ],
  },
];

const orderedGroups = groups.toSorted((a, b) =>
  (b.startedOn ?? '').localeCompare(a.startedOn ?? ''),
);

const formats = {
  online: 'online',
  ebook: 'e-book',
  audiobook: 'audiobook',
  print: 'papier',
};

function renderBook(book) {
  const title = escape(book.title);
  const links = Object.entries(formats).flatMap(([key, label]) => {
    const url = book.links?.[key]?.trim();
    return url ? [`<li><a href="${escape(url)}" aria-label="${label} — ${title}">${label}</a></li>`] : [];
  });

  return `<li class="book">
          <h3><a href="${escape(book.goodreads)}" aria-label="${title} w Goodreads">${title} <span class="external-arrow" aria-hidden="true"></span></a></h3>
          ${links.length ? `<ul class="formats" role="list">${links.join('')}</ul>` : ''}
        </li>`;
}

function renderGroup(group, index) {
  const id = `grupa-${index + 1}`;
  return `<section class="book-group" aria-labelledby="${id}">
        <h2 id="${id}">${group.startedOn ? '<span class="series-label">Seria</span> ' : ''}${escape(group.name)}</h2>
        <ul class="book-list" role="list">${group.books.map(renderBook).join('\n')}</ul>
      </section>`;
}

const html = `<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#0b0b0d">
  <meta name="description" content="Książki Marii Dunkel.">
  <title>Książki | Maria Dunkel</title>
  <link rel="stylesheet" href="assets/catalog/style.css">
</head>
<body>
  <header class="site-header frame">
    <span class="wordmark">Maria Dunkel</span>
    <a class="author-site" href="https://mariadunkel.art/">Strona autorska <span class="external-arrow" aria-hidden="true"></span></a>
  </header>
  <main class="frame">
    <div class="page-heading">
      <h1>Książki</h1>
      <img class="author-mark" src="assets/catalog/MD-logo.jpg" width="940" height="1136" alt="" fetchpriority="high">
    </div>
    <div class="catalog">
      ${orderedGroups.map(renderGroup).join('\n')}
    </div>
  </main>
  <footer class="site-footer frame"><small>© Maria Dunkel</small></footer>
</body>
</html>
`;

const source = new URL('../static/', import.meta.url);
const output = new URL('../dist/', import.meta.url);
const assets = new URL('assets/catalog/', output);

await mkdir(assets, { recursive: true });
await Promise.all([
  copyFile(new URL('catalog.css', source), new URL('style.css', assets)),
  copyFile(new URL('MD-logo.jpg', source), new URL('MD-logo.jpg', assets)),
  copyFile(new URL('fonts/SourceSerif4Variable-Roman.ttf.woff2', source), new URL('source-serif-4.woff2', assets)),
  copyFile(new URL('fonts/source-serif-4-LICENSE.txt', source), new URL('source-serif-4-LICENSE.txt', assets)),
]);
await writeFile(new URL('index.html', output), html);
