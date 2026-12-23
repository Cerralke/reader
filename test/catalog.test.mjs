import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile, readdir, mkdir, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { renderCatalog } from '../scripts/catalog.mjs';

test('catalog lists only the supplied purchase links for each book', async () => {
  const output = new URL('../dist/', import.meta.url);
  await mkdir(new URL('chapters/', output), { recursive: true });
  await writeFile(new URL('chapters/obsolete.html', output), 'old page');
  execFileSync(process.execPath, [fileURLToPath(new URL('../scripts/build-catalog.mjs', import.meta.url))]);
  assert.deepEqual((await readdir(output)).sort(), ['assets', 'index.html']);
  assert.deepEqual(await readdir(new URL('assets/', output)), ['catalog']);
  const html = await readFile(new URL('../dist/index.html', import.meta.url), 'utf8');
  const links = [...html.matchAll(/<a href="([^"]+)" aria-label="(e-book|papier|audiobook) — ([^"]+)">/g)]
    .map(([, url, format, title]) => [title, format, url]);
  assert.doesNotMatch(html, /<script|href="[^"]*\.epub|>online<|href="[^"]*chapters\//i);
  const groups = JSON.parse(await readFile(new URL('../books.json', import.meta.url), 'utf8'));
  const labels = { ebook: 'e-book', print: 'papier', audiobook: 'audiobook' };
  const expected = groups.flatMap(group => group.books.flatMap(book =>
    Object.entries(book.links ?? {}).filter(([, url]) => url.trim()).map(([key, url]) =>
      [book.title, labels[key], new URL(url).href]),
  ));
  const decode = value => value.replaceAll('&lt;', '<').replaceAll('&gt;', '>')
    .replaceAll('&quot;', '"').replaceAll('&amp;', '&');
  assert.deepEqual(links.map(entry => entry.map(decode)).sort(), expected.sort());
});

test('series are newest first, volumes keep their order and standalones come last', () => {
  const html = renderCatalog([
    { name: 'Poza serią', books: [{ title: 'Samodzielna' }] },
    { name: 'Starsza', startedOn: '2021-01-01', books: [{ title: 'Starszy tom' }] },
    { name: 'Nowsza', startedOn: '2024-01-01', books: [{ title: 'Zima' }, { title: 'Lato' }] },
  ]);
  assert.match(html, /Nowsza.*Zima.*Lato.*Starsza.*Starszy tom.*Poza serią.*Samodzielna/s);
  assert.doesNotMatch(html, /class="formats"/);
});

function sample(links) {
  return renderCatalog([{ name: 'Poza serią', books: [{ title: 'A & B', links }] }]);
}

test('independent format links include optional audio and preserve query parameters', () => {
  const html = sample({
    audiobook: 'https://example.org/audio?a=1&b=2',
    print: 'https://example.org/paper',
    ebook: 'https://example.org/ebook',
  });
  assert.match(html, /e-book — A &amp; B.*papier — A &amp; B.*href="https:\/\/example.org\/audio\?a=1&amp;b=2" aria-label="audiobook — A &amp; B"/s);
  assert.doesNotMatch(sample({ audiobook: 'https://example.org/audio' }), /aria-label="(papier|e-book) —/);
});

test('rejects unknown formats, local chapter paths and unsafe links', () => {
  assert.throws(() => sample({ online: 'https://example.org/' }), /Unknown format/);
  for (const ebook of ['/chapters/1', 'javascript:alert(1)', 'https://user:pass@example.org/']) {
    assert.throws(() => sample({ ebook }));
  }
});
