# Book Reader

A small TypeScript engine that turns one book's Markdown into a quiet static reading website with an optional author-only, reflowable EPUB 3 export. The reader can link to a separately configured ebook destination; author exports stay outside the published website. Both formats use the same parsed chapters. No framework, remote fonts, analytics, backend, or reader account.

## Develop the engine

Use Node.js 22 or 24 LTS and npm:

```sh
npm ci
npm test
npm run example
node lib/cli.js dev example
```

The example uses `/example-book/` as its base path. The dev server redirects its root to that path. Open the local server on port 3000 in your own browser. Changes to book files trigger rebuilds; refresh to see the result. A failed rebuild keeps the last successful output and reports the error in the terminal. Stop with Ctrl+C. Dev requires HTML enabled. Any configured EPUB is written outside the served website.

```sh
npm run test:browser
EPUBCHECK_JAR=/path/to/epubcheck.jar npm run check:epub
```

Browser tests need Chromium (default `/usr/bin/chromium`, override with `CHROMIUM_PATH`). They exercise mobile layout, navigation without JS, fixed light typography, the separate purchase button and centered table of contents, absence of reading scripts, absence of EPUB downloads, rebuilds, and axe WCAG checks. These checks complement human accessibility review.

Download EPUBCheck from its [official releases](https://github.com/w3c/epubcheck/releases), extract the archive intact, and use Java 11+. `check:epub` rebuilds the example before validation and preserves EPUBCheck's exit status. For another book:

```sh
java -jar /path/to/epubcheck.jar my-book/example-novel.epub
```

## Book catalog

Run `npm run build:catalog` to generate the Polish catalog at `dist/index.html`. Publish the contents of `dist/` at the root of the catalog domain. The catalog does not need JavaScript in the browser. The single-book build still writes to the selected book's own `dist/` directory.

GitHub Pages publishes `dist/` on pushes to `develop` through the Publish catalog workflow. The repository's Pages source is GitHub Actions. For `biblioteka.mariadunkel.art`, set the custom domain in the repository's Pages settings and point the DNS CNAME for `biblioteka` to `cerralke.github.io`. Enable Enforce HTTPS once GitHub has issued the certificate.

Edit the book groups in `scripts/build-catalog.mjs`. Set `startedOn` to the publication date of the first volume of each series, in `YYYY-MM-DD` format. Series appear newest first, followed by the undated “Poza serią” group. Place books in their series in volume order and provide a Goodreads URL for each title. Add only the supplied format destinations in the optional `links` object, using `online`, `ebook`, `audiobook` and `print` as keys. The `online` destination can be a root-relative path to a reader published on the same domain. Different formats may point to the same seller page. `npm test` verifies the generated destinations and format labels of the current catalog.

The author mark and palette come from the [Maria Dunkel author site](https://github.com/Cerralke/landing-page). The catalog uses the bundled Source Serif 4 font.

## Install in a separate book repository

`@your-scope/book-reader` is a **placeholder**, not a published package or claimed npm identity. Choose an available package name in `package.json` before publishing. The executable is always `book-reader`. No package has been published by this project setup.

To test locally:

```sh
# In the engine repository:
npm pack
# In a separate book repository:
npm init -y
npm install /absolute/path/to/your-scope-book-reader-0.1.0.tgz
npx book-reader build
npx book-reader dev
```

After you publish under your chosen package name, install that package with npm; the CLI commands remain the same. Engine source stays in its own repository. Packaged files include compiled JavaScript, declarations, license, documentation and the example source, excluding generated example output.

## Book layout and configuration

```text
my-book/
  book.yaml
  chapters/
    001.md
    002.md
  assets/
    cover.png
```

```yaml
title: "Example Novel"
author: "Author Name"
language: en
description: "A short description."
cover: assets/cover.png
basePath: /my-book/
siteUrl: https://example.com
chapters:
  - chapters/002.md
  - chapters/001.md
output:
  html: true
  epub: true
```

`title`, `author`, `language` and a nonempty explicit `chapters` list are required. List order is publication order, independent of filenames. UTF-8 and Polish are supported throughout. Optional fields: description, cover, downloadUrl, basePath (default `/`), siteUrl (HTTP(S) origin), output (both default true). At least one format must be enabled. `siteUrl` plus `basePath` produces an absolute XML sitemap. Without an origin, a portable path inventory `sitemap.txt` is emitted; configure the origin before submitting a sitemap to search engines.

Chapter titles come from YAML frontmatter `title`, then the first Markdown H1, then `Chapter N`. The first Markdown H1 is removed from body content because the page renders its title. Other H1 headings become H2. Frontmatter metadata beyond title is currently ignored. Use H2 and deeper headings for chapter sections.

```markdown
---
title: A quiet morning
---

A paragraph with *emphasis* and **strong emphasis**.

> A quotation.

## A section

![Descriptive alternative text](../assets/illustration.png)

---

[Next chapter](002.md)
```

Link to another chapter using its Markdown path relative to the current chapter. Stable public URLs are derived from the source path, so editing a title does not change its URL. Moving/renaming a source file does change it. Local images must be under `assets/` and use PNG, JPEG, GIF or WebP, with simple ASCII filenames. Only referenced assets are copied/embedded. PNG/JPEG are recommended for older EPUB readers. External HTTP(S) and mailto links are allowed; remote images are rejected to keep reading private and EPUB self-contained. Raw HTML is escaped; unsafe link schemes cannot execute. Files and symlinks escaping the book directory are rejected. Input configuration and files should still be controlled by the publisher.

## Commands and output

```sh
book-reader build [book-directory]
book-reader build --format html
book-reader build --format epub
book-reader build --format all
book-reader dev [book-directory] --port 3000
```

Directory defaults to the current directory. Format flags override `output`. `html` builds only the website. `epub` produces only an author export. `all` generates both, but never puts an EPUB into the website. The EPUB is written as `<book-title-slug>.epub` beside `book.yaml`, and its absolute location is returned as `epubFile` by the API. This generated export is overwritten on rebuild and may remain locally after EPUB output is disabled. Builds stage the complete output before replacing `dist/`; **dist is generated and replaced, so keep your own files elsewhere**. Do not run simultaneous builds against one book directory.

```text
dist/
  index.html
  chapters/chapter-<stable-id>.html
  assets/reader.css
  assets/cover.png
  sitemap.xml
```

Deploy only the contents of `dist` to any static host at the configured base path. All generated site navigation, images and styling work under a subpath. No rewrite rules are needed. The book URL opens the cover as the first reading page, directly below the header, with a Next page link to the first chapter. The cover has its own entry in the menu and the first chapter links back to it. Without a configured cover, the book URL opens the first chapter directly. There is no separate title/author introduction block. A sticky header places the title on the left, a native table-of-contents disclosure in the center and the configured “Kup e-book” (English: “Buy e-book”) button on the right. The disclosure contains only the cover and chapters. On small screens the title and purchase button share the top row; the table-of-contents control spans the full row underneath. Chapter pages retain their stable URLs. There are no generated EPUB files in `dist`, even with `--format all` or `output.epub: true`. An optional “Kup e-book” (English: “Buy e-book”) action appears separately on the right of the header on the entry page and every chapter and links to the configured `downloadUrl` independently of EPUB generation. Rebuilding also removes an old `dist/downloads` directory. If deploying over an older release, **replace the remote output or delete previously uploaded EPUB files**; a local rebuild cannot remove files left on a hosting server. Author EPUB exports must remain outside the published directory.

To show the secondary ebook action throughout a book's reader, add its destination in that book's `book.yaml`:

```yaml
downloadUrl: https://example.com/ebooks/my-book
```

The optional URL must be an absolute HTTP(S) address without embedded credentials. When omitted, the action is absent. The link works without JavaScript and navigates in the same tab; it has no `download` attribute and does not initiate local file generation or downloading. The destination controls what happens after navigation. It is used as configured, independently of `basePath` and `output.epub`. Each book can specify its own destination. The engine does not contact this URL during a build or page load.

## Reading and accessibility

The reader presents the book as a literary sample, with a purchase destination configured separately for each book. Semantic pages, skip link, native menu, visible focus, chapter navigation and responsive widths work without JavaScript. The reader publishes no scripts and does not read or write browser storage. There is no saved reading position, resume link, or appearance settings. Previously saved preferences and bookmarks are ignored.

Text uses locally bundled Source Serif 4, dark text on a warm light reading surface, a line height of 1.85 and a comfortable column width. The surrounding surface, header, menu and chapter navigation use the author site’s near-black #0b0b0d palette with warm white #e5e0da text and muted #aaa5a0 accents. The palette stays the same regardless of OS theme. Browser zoom and native accessibility tools remain available. Only the regular and italic Source Serif 4 font files and their license are published in `assets/fonts/`. EPUB typography remains controlled by the ebook reader.

English and Polish interface strings live in `src/reader.ts`; add another small dictionary there. Unrecognized languages fall back to English UI while preserving the book's document language. EPUB leaves typography and theme to the reading system. Author-supplied image descriptions and heading structure still need review. No WCAG certification or device compatibility certification is claimed.

## Modules and API

- `content.ts`: validated configuration, safe files, one Markdown parser and shared model.
- `html.ts` / `reader.ts`: static templates, fixed typography and the purchase button and table-of-contents menu.
- `epub.ts`: EPUB 3 package, navigation, spine, XHTML, CSS and embedded images using fflate ZIP.
- `index.ts`: staged multi-format build.
- `cli.ts` / `dev.ts`: CLI and loopback-only development server with polling rebuilds.

```ts
import { build, loadBook, configFrom } from '@your-scope/book-reader';
await build('./my-book', { format: 'all' });
```

The EPUB implementation is deliberately small: no conversion process or separate Markdown pipeline. The first ZIP member is uncompressed `mimetype`, with container, OPF metadata, ordered spine and navigation. EPUBCheck is the compliance gate. A publication identifier is derived from book metadata/content; modification metadata records build time. Archives are not byte-for-byte reproducible across build times.

## Current limits

No footnotes, Markdown heading anchors/fragment links, arbitrary downloadable assets, raw HTML, SVG, custom themes, plugins or live browser reload. Invalid/unsupported local links fail explicitly rather than becoming broken output. No automatic image conversion; use broadly supported image formats for older readers. One process should build a given book at a time. The server is for trusted local development, not production. Large books and images are processed in memory. EPUBCheck and automated Chromium/axe checks do not replace real Apple Books, Kobo, PocketBook and Thorium testing; those device/app checks remain manual. Kindle may require conversion or delivery through supported Amazon services.

MIT licensed. The example prose and generated abstract cover are included under the same license.

Bundled fonts retain their separate licenses; see [font sources and licenses](static/fonts/SOURCES.md).
