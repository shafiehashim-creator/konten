// usage: node tools/stills.js outdir beat1 beat2 ...   (beats, 0.6 s each)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [out, ...beats] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  const errs = []; page.on('pageerror', e => errs.push(e.message)); page.on('console', m => m.type() === 'error' && errs.push(m.text()));
  await page.goto('file://' + path.resolve(__dirname, '../index.html') + '?render=1');
  await page.evaluate(() => window.ready);
  for (const b of beats) {
    await page.evaluate(b => window.seek(b * window.B), +b);
    await page.locator('canvas').screenshot({ path: `${out}/b${String(b).padStart(6, '0')}.png` });
  }
  if (errs.length) console.log('ERRORS', errs);
  await browser.close();
})();
