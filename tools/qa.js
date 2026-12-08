// Automated checks: crawls every internal page from the sitemap + links,
// reports console errors, failed requests, broken links/anchors, missing alt/title/description/h1.
// Usage: python3 tools/serve.py &  then  node tools/qa.js
const { chromium } = require('playwright');
const BASE = process.env.BASE || 'http://127.0.0.1:8000';
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext();
  await ctx.route('https://formspree.io/**', r => r.fulfill({ status: 200, body: '{"ok":true}' }));
  const page = await ctx.newPage();
  const queue = ['/'], seen = new Set(), problems = [], anchorsToCheck = [];
  let errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push('pageerror: ' + e.message));
  page.on('response', r => { if (r.status() >= 400 && r.url().startsWith(BASE)) errs.push(`HTTP ${r.status()} ${r.url().replace(BASE, '')}`); });
  const sm = await (await fetch(BASE + '/sitemap.xml')).text();
  for (const m of sm.matchAll(/<loc>https:\/\/touronda\.com([^<]*)<\/loc>/g)) queue.push(m[1]);
  while (queue.length) {
    const p = queue.shift(); if (seen.has(p)) continue; seen.add(p);
    errs = [];
    const res = await page.goto(BASE + p, { waitUntil: 'load' });
    if (!res || res.status() !== 200) { problems.push(`${p}: status ${res && res.status()}`); continue; }
    const info = await page.evaluate(() => ({
      links: [...document.querySelectorAll('a[href]')].map(a => a.getAttribute('href')),
      ids: [...document.querySelectorAll('[id]')].map(e => e.id),
      noAlt: [...document.querySelectorAll('img:not([alt])')].length,
      h1: document.querySelectorAll('h1').length,
      title: document.title, desc: (document.querySelector('meta[name=description]') || {}).content || '',
      canonical: (document.querySelector('link[rel=canonical]') || {}).href || '',
      hreflang: document.querySelectorAll('link[hreflang]').length, lang: document.documentElement.lang,
      brochure: !!document.querySelector('.brochure-site-header'),
    }));
    if (!info.brochure) {
      if (info.h1 !== 1) problems.push(`${p}: ${info.h1} h1`);
      if (!info.desc) problems.push(`${p}: no meta description`);
      if (info.title.length > 70) problems.push(`${p}: title ${info.title.length} chars`);
      if (info.desc.length > 165) problems.push(`${p}: description ${info.desc.length} chars`);
    }
    if (info.noAlt) problems.push(`${p}: ${info.noAlt} img without alt`);
    errs.forEach(e => problems.push(`${p}: ${e}`));
    for (const href of info.links) {
      if (/^(mailto:|tel:|https?:\/\/(?!touronda\.com))/.test(href)) continue;
      const u = new URL(href, BASE + p);
      if (u.origin !== BASE) continue;
      const path = u.pathname;
      if (/\.(pdf|png|jpg|webp)$/.test(path)) { if (!seen.has(path)) { seen.add(path); const r = await fetch(BASE + path); if (r.status !== 200) problems.push(`${p}: broken file ${path}`); } continue; }
      if (u.hash) anchorsToCheck.push([p, path, u.hash.slice(1)]);
      if (!seen.has(path)) queue.push(path);
    }
  }
  // anchors
  const idCache = {};
  for (const [from, path, id] of anchorsToCheck) {
    if (!idCache[path]) { await page.goto(BASE + path); idCache[path] = new Set(await page.evaluate(() => [...document.querySelectorAll('[id]')].map(e => e.id))); }
    if (!idCache[path].has(decodeURIComponent(id))) problems.push(`${from}: missing anchor ${path}#${id}`);
  }
  console.log(`Checked ${[...seen].filter(s => !/\.(pdf|png|jpg|webp)$/.test(s)).length} pages, ${anchorsToCheck.length} anchor links.`);
  console.log(problems.length ? 'PROBLEMS:\n' + [...new Set(problems)].join('\n') : 'No problems found.');
  await browser.close();
})();
