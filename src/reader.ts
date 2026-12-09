export const css=`
:root{color-scheme:dark;--bg:#0b0b0d;--fg:#e5e0da;--muted:#aaa5a0;--line:#393437;font-size:100%;background:var(--bg);color:var(--fg);scroll-padding-top:6rem}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;padding:0 clamp(.5rem,2.5vw,2rem) 4rem}
a{color:inherit;text-underline-offset:.2em}
a:hover{text-decoration-thickness:2px}
:focus-visible{outline:3px solid currentColor;outline-offset:5px}
header,main,footer{max-width:52rem;margin-inline:auto}
header,footer{font:1rem/1.6 system-ui,sans-serif}
header{position:sticky;top:0;z-index:5;display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center;gap:1rem;padding-block:1.1rem;background:var(--bg);border-bottom:1px solid var(--line)}
.book-name{font-family:"Source Serif 4",Georgia,serif;font-size:.875rem;letter-spacing:.08em;text-decoration:none;overflow-wrap:anywhere}.book-name:hover{text-decoration:underline}
main{color-scheme:light;background:#faf9f6;color:#24231f;--muted:#625f56;--line:#d8d5cc;font-family:"Source Serif 4",Georgia,serif;font-size:clamp(1.125rem,1rem + .4vw,1.25rem);line-height:1.85;overflow-wrap:anywhere;padding:clamp(1.5rem,5vw,4rem) clamp(1.25rem,5vw,4rem)}
h1,h2,h3,h4,h5,h6{line-height:1.25;font-weight:500;text-wrap:balance;margin:2em 0 .8em}
h1{font-size:clamp(2rem,6vw,3.25rem);margin-top:.25em;letter-spacing:-.025em}
p{margin:0 0 1.25em}
blockquote{margin:1.8em 0;padding-left:1.25em;border-left:2px solid var(--line);font-style:italic}
hr{border:0;text-align:center;margin:2.5em 0}
hr:after{content:'⁂';letter-spacing:.4em}
img{max-width:100%;height:auto}
pre{overflow:auto}
table{display:block;overflow:auto}
code{font-size:.9em}
footer{margin-top:2rem;padding-top:1.5rem;color:var(--muted);border-top:1px solid var(--line)}
footer nav{display:flex;gap:1.5rem;justify-content:space-between;flex-wrap:wrap}
.cover-page{display:grid;place-items:center;padding:1rem}
.cover{display:block;width:auto;height:auto;max-width:100%;max-height:calc(100svh - 13rem);object-fit:contain}
#reader-menu{grid-column:2;justify-self:center}
summary{cursor:pointer;min-height:44px;padding:.6rem .85rem;border:1px solid var(--line);font-size:.75rem;letter-spacing:.12em;text-transform:uppercase}
.menu-panel{position:absolute;left:50%;transform:translateX(-50%);width:min(22rem,calc(100vw - 2rem));max-height:70vh;overflow:auto;background:var(--bg);border:1px solid var(--line);padding:1rem;box-shadow:0 .4rem 1rem #0008}
#book-buy{grid-column:3;justify-self:end;display:inline-flex;align-items:center;justify-content:center;min-height:44px;font-size:.875rem;background:var(--fg);color:var(--bg);padding:.6rem .85rem;text-align:center;text-decoration:none;font-weight:600}
#book-buy:hover{text-decoration:underline}
.toc{list-style:none;padding:0;margin:0}
.toc li+li{border-top:1px solid var(--line)}
.toc a{display:block;padding:.75rem 0}
.skip{position:absolute;top:-10rem}
.skip:focus{position:fixed;top:1rem;background:var(--bg);padding:1rem;z-index:10}
@media(max-width:40rem){header{grid-template-columns:minmax(0,1fr) auto;gap:.75rem;padding-block:.75rem}.book-name{grid-column:1;grid-row:1}#reader-menu{grid-column:1/-1;grid-row:2;justify-self:stretch}summary{text-align:center;font-size:.75rem;letter-spacing:.06em;padding:.6rem .75rem}#book-buy{grid-column:2;grid-row:1;font-size:.75rem;padding:.6rem .65rem}}
@media print{header,footer{display:none}body{padding:0}:root{background:white;color:black}main{max-width:none;padding:0;background:white;color:black}}
`;
export const translations={
 en:{home:'Table of contents',cover:'Cover',nextPage:'Next page',previousPage:'Previous page',buy:'Buy e-book',previous:'Previous chapter',next:'Next chapter',skip:'Skip to content'},
 pl:{home:'Spis treści',cover:'Okładka',nextPage:'Następna strona',previousPage:'Poprzednia strona',buy:'Kup e-book',previous:'Poprzedni rozdział',next:'Następny rozdział',skip:'Przejdź do treści'}
};
