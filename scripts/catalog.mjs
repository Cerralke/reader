function escape(value) {
  return value.replaceAll('&', '&amp;').replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;').replaceAll('"', '&quot;');
}

function externalLink(value) {
  const url = new URL(value);
  if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password) {
    throw new Error('Expected an external HTTP(S) link without credentials');
  }
  return escape(url.href);
}

const formats = {
  ebook: 'e-book',
  print: 'papier',
  audiobook: 'audiobook',
};

function renderBook(book) {
  const title = escape(book.title);
  const heading = book.goodreads
    ? `<a href="${externalLink(book.goodreads)}" aria-label="${title} w Goodreads">${title} <span class="external-arrow" aria-hidden="true"></span></a>`
    : title;
  for (const key of Object.keys(book.links ?? {})) {
    if (!Object.hasOwn(formats, key)) throw new Error(`Unknown format for ${book.title}: ${key}`);
  }
  const links = Object.entries(formats).flatMap(([key, label]) => {
    const url = book.links?.[key]?.trim();
    return url ? [`<li><a href="${externalLink(url)}" aria-label="${label} — ${title}">${label}</a></li>`] : [];
  });

  return `<li class="book">
          <h3>${heading}</h3>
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

export function renderCatalog(groups) {
  const orderedGroups = groups.toSorted((a, b) =>
    (b.startedOn ?? '').localeCompare(a.startedOn ?? ''),
  );
  return `<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#0b0b0d">
  <meta name="description" content="Książki Marii Dunkel według serii. Sprawdź dostępne wydania i kolejność tomów.">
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
}
