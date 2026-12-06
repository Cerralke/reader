"""Optional headless check using an already installed Python Playwright + Chromium.
Not a publication dependency; first generate private/preview from example/library.json.
"""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
(root/'private/verification').mkdir(parents=True,exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root/'private/preview')))
Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 for width in [320,768,1280]:
  context=browser.new_context(viewport={'width':width,'height':900})
  page=context.new_page();errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(origin);page.get_by_role('link',name='Światło między stronami').click()
  page.get_by_role('link',name='Czytaj za darmo online').click()
  page.get_by_role('link',name='Na drugiej stronie',exact=True).click()
  assert page.url.endswith('#druga-strona')
  assert page.locator('h1').inner_text()=='Światło między stronami'
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  page.get_by_role('button',name='Włącz ciemny motyw').click()
  assert page.locator('html').get_attribute('data-theme')=='dark'
  page.reload();assert page.locator('html').get_attribute('data-theme')=='dark'
  assert page.evaluate('Object.keys(localStorage)')==['library-theme']
  assert page.evaluate("document.fonts.load('italic 400 18px Literata', 'Żółć').then(x=>x.length)")>=1
  page.goto(origin+'/swiatlo-miedzy-stronami/czytaj/')
  page.keyboard.press('Tab');assert page.locator('.skip').evaluate('(el)=>el === document.activeElement')
  page.keyboard.press('Enter');assert page.url.endswith('#main')
  assert not errors,errors
  page.screenshot(path=str(root/f'private/verification/reader-{width}.png'),full_page=True)
  page.goto(origin);page.screenshot(path=str(root/f'private/verification/catalog-{width}.png'),full_page=True)
  page.goto(origin+'/swiatlo-miedzy-stronami/czytaj/')
  page.evaluate("document.documentElement.style.fontSize='200%'")
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  context.close()
 nojs=browser.new_context(java_script_enabled=False,viewport={'width':320,'height':800})
 page=nojs.new_page();page.goto(origin+'/swiatlo-miedzy-stronami/czytaj/')
 assert page.locator('#theme-toggle').is_hidden()
 page.get_by_role('link',name='Na drugiej stronie',exact=True).click()
 assert page.url.endswith('#druga-strona')
 page.get_by_role('link',name='Karta książki',exact=True).click()
 assert page.get_by_role('link',name='Czytaj za darmo online').is_visible()
 nojs.close()
 blocked=browser.new_context()
 blocked.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw Error('blocked')}})")
 page=blocked.new_page();page.goto(origin+'/swiatlo-miedzy-stronami/czytaj/')
 page.get_by_role('button',name='Włącz ciemny motyw').click()
 assert page.locator('html').get_attribute('data-theme')=='dark'
 blocked.close();browser.close()
server.shutdown()
print('OK: Chromium 320/768/1280, katalog/karta/czytnik, kotwice, klawiatura, fonty, motyw, brak JS i zablokowany storage.')
