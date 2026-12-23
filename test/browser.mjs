import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { chromium } from 'playwright-core';

const require = createRequire(import.meta.url);
const index = new URL('../dist/index.html', import.meta.url);

test('catalog fits mobile and desktop, with keyboard-accessible links', async t => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium',
  });
  t.after(() => browser.close());
  const page = await browser.newPage();
  const failed = [];
  page.on('requestfailed', request => failed.push(request.url()));
  await page.goto(index.href);
  await page.evaluate(() => document.fonts.ready);
  assert.deepEqual(failed, []);
  assert.ok(await page.evaluate(() => document.fonts.check('16px "Source Serif 4"')));
  assert.equal(await page.locator('script').count(), 0);

  for (const link of await page.locator('a').all()) {
    await page.keyboard.press('Tab');
    assert.ok(await link.evaluate(el => el === document.activeElement && el.matches(':focus-visible')));
  }

  for (const width of [320, 390, 600, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 850 });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    for (const link of await page.locator('a').all()) {
      await link.click({ trial: true });
    }
  }

  await page.addScriptTag({ path: require.resolve('axe-core/axe.min.js') });
  const errors = await page.evaluate(async () => (await axe.run(document, {
    runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21aa', 'wcag22aa'] },
  })).violations.map(v => v.id));
  assert.deepEqual(errors, []);
});
