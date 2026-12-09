import {readFile} from 'node:fs/promises';

// Resolve relative to the installed package, never to the book's working directory.
export async function fontAssets():Promise<Map<string,Uint8Array>> {
  const directory=new URL('../static/fonts/',import.meta.url);
  const assets=new Map<string,Uint8Array>();
  for(const name of ['fonts.css','SourceSerif4Variable-Roman.ttf.woff2','SourceSerif4Variable-Italic.ttf.woff2','source-serif-4-LICENSE.txt']) {
    assets.set('assets/fonts/'+name,await readFile(new URL(name,directory)));
  }
  return assets;
}
