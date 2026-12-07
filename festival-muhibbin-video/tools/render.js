// usage: node tools/render.js framesDir [workers]  -> framesDir/f00000.jpg ... (60 fps)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const out = process.argv[2], nw = +(process.argv[3] || 4);
  const browser = await chromium.launch();
  const total = await (async () => { const p = await browser.newPage(); await p.goto('file://' + path.resolve(__dirname, '../index.html') + '?render=1'); await p.evaluate(() => window.ready); const n = await p.evaluate(() => Math.round(window.DUR * window.FPS)); await p.close(); return n; })();
  const errs = [];
  await Promise.all([...Array(nw)].map(async (_, w) => {
    const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
    page.on('pageerror', e => errs.push(e.message));
    await page.goto('file://' + path.resolve(__dirname, '../index.html') + '?render=1');
    await page.evaluate(() => window.ready);
    for (let f = w; f < total; f += nw) {
      await page.evaluate(f => window.seek(f / window.FPS), f);
      await page.screenshot({ path: `${out}/f${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 95 });
      if (w === 0 && f % 600 === 0) console.log('frame', f, '/', total);
    }
  }));
  if (errs.length) console.log('ERRORS', errs.slice(0, 5));
  await browser.close();
})();
