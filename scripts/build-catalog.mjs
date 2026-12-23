import { copyFile, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { renderCatalog } from './catalog.mjs';

const groups = JSON.parse(await readFile(new URL('../books.json', import.meta.url), 'utf8'));
const html = renderCatalog(groups);
const source = new URL('../static/', import.meta.url);
const output = new URL('../dist/', import.meta.url);
const assets = new URL('assets/catalog/', output);

await rm(output, { recursive: true, force: true });
await mkdir(assets, { recursive: true });
await Promise.all([
  copyFile(new URL('catalog.css', source), new URL('style.css', assets)),
  copyFile(new URL('MD-logo.jpg', source), new URL('MD-logo.jpg', assets)),
  copyFile(new URL('fonts/SourceSerif4Variable-Roman.ttf.woff2', source), new URL('source-serif-4.woff2', assets)),
  copyFile(new URL('fonts/source-serif-4-LICENSE.txt', source), new URL('source-serif-4-LICENSE.txt', assets)),
]);
await writeFile(new URL('index.html', output), html);
