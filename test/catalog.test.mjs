import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

test('catalog lists only the supplied purchase links for each book', async () => {
  execFileSync(process.execPath, [fileURLToPath(new URL('../scripts/build-catalog.mjs', import.meta.url))]);
  const html = await readFile(new URL('../dist/index.html', import.meta.url), 'utf8');
  const links = [...html.matchAll(/<a href="([^"]+)" aria-label="(e-book|papier|online|audiobook) — ([^"]+)">/g)]
    .map(([, url, format, title]) => [title, format, url]);
  assert.deepEqual(links, [
    ['Drapieżcy Bezkresu', 'e-book', 'https://sagapl.publica.la/library/search/drapie%C5%BCcy%20bezkresu'],
    ['Pieśń węży', 'e-book', 'https://inanna.pl/ksiazka/piesn-wezy'],
    ['Pieśń węży', 'papier', 'https://inanna.pl/ksiazka/piesn-wezy'],
  ]);
});
