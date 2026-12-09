// Takes review screenshots into docs/screenshots (PC 1440, tablet iPad, mobile iPhone 13).
const { chromium, devices } = require('playwright');
const BASE = process.env.BASE || 'http://127.0.0.1:8000';
const OUT = __dirname + '/../docs/screenshots/';
const shots = [
  ['home-en', '/'], ['home-es', '/es/'], ['service-edu-en', '/b2b/educational-travel/'],
  ['programs-en', '/programs/'], ['about-es', '/es/sobre-nosotros/'], ['resources-en', '/resources/'],
];
const views = { pc: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 },
                tablet: { ...devices['iPad (gen 7)'] }, mobile: { ...devices['iPhone 13'] } };
(async () => {
  const b = await chromium.launch();
  for (const [vn, vopt] of Object.entries(views)) {
    const ctx = await b.newContext(vopt); const p = await ctx.newPage();
    for (const [name, path] of shots) {
      if (vn === 'tablet' && !name.startsWith('home')) continue;
      await p.goto(BASE + path, { waitUntil: 'networkidle' });
      await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 700) { window.scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 120)); } await new Promise(r => setTimeout(r, 400)); window.scrollTo({ top: 0, behavior: 'instant' }); });
      await p.waitForTimeout(300);
      await p.screenshot({ path: `${OUT}${name}-${vn}.jpg`, fullPage: true });
      if (name === 'home-en') await p.screenshot({ path: `${OUT}${name}-${vn}-firstview.jpg` });
    }
    if (vn === 'mobile') {
      await p.goto(BASE + '/'); await p.click('.menu-toggle'); await p.click('#mobile-panel button[aria-controls="m-b2b"]');
      await p.waitForTimeout(300); await p.screenshot({ path: `${OUT}menu-open-mobile.jpg` });
      await p.goto(BASE + '/company-profile'); await p.waitForTimeout(500); await p.screenshot({ path: `${OUT}brochure-mobile.jpg` });
    }
    if (vn === 'pc') {
      await p.goto(BASE + '/'); await p.hover('.nav-item.has-dropdown:nth-of-type(4) .nav-toggle'); await p.waitForTimeout(300);
      await p.screenshot({ path: `${OUT}dropdown-pc.jpg`, clip: { x: 0, y: 0, width: 1440, height: 520 } });
    }
    await ctx.close();
  }
  await b.close(); console.log('ok');
})();
