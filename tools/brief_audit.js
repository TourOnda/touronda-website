// Checks the site against the owner's handover brief (structure, menu, footer, language, SEO, mobile).
// Usage: python3 tools/serve.py &  then  node tools/brief_audit.js
const { chromium, devices } = require('playwright');
const B = process.env.BASE || 'http://127.0.0.1:8000';
const out = []; const R = (ok, sec, msg) => out.push(`${ok ? 'PASS' : 'FAIL'} [${sec}] ${msg}`);
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } }); const p = await ctx.newPage();
  for (const lang of ['en', 'es']) {
    await p.goto(B + (lang === 'en' ? '/' : '/es/'));
    // 3. home order: Hero -> About -> Services -> Key Programs -> Contact (contact right after key programs)
    const order = await p.evaluate(() => [...document.querySelectorAll('main > section')].map(s => s.id));
    R(JSON.stringify(order) === JSON.stringify(['home', 'about', 'services', 'programs', 'contact']), '3', `${lang} home section order = ${order.join(' → ')}`);
    // 3.1 header
    const nav = await p.evaluate(() => ({ top: [...document.querySelectorAll('.main-nav .nav-list > li > a, .main-nav .nav-list > li > button')].map(e => e.innerText.trim()),
      dd: [...document.querySelectorAll('.main-nav .dropdown')].map(d => [...d.querySelectorAll('a:not(.dropdown-all)')].map(a => a.textContent.trim())),
      quote: document.querySelector('.header-quote')?.getAttribute('href'), lang: [...document.querySelectorAll('.lang-switch > *')].map(e => e.innerText.trim()).filter(Boolean),
      logo: document.querySelector('.brand')?.getAttribute('href'), fixed: getComputedStyle(document.querySelector('.site-header')).position }));
    if (lang === 'en') {
      R(JSON.stringify(nav.top) === JSON.stringify(['About', 'Private Tour', 'B2B Service', 'Programs', 'Contact Us']), '3.1', 'top menu: ' + nav.top.join(' / '));
      // owner feedback 2026-11-30 #21: Silver / Family pages merged into Tailor-Made, so Private Tour is a direct link
      const pt = await p.evaluate(() => document.querySelector('.main-nav .nav-list > li:nth-child(2) > a')?.getAttribute('href'));
      R(pt === '/private-tour/tailor-made-tour/', '3.1', 'Private Tour → Tailor-Made Tour (' + pt + ')');
      R(JSON.stringify(nav.dd[0]) === JSON.stringify(['Group Tour', 'Educational Travel', 'Corporate & MICE']), '3.1', 'B2B Service: ' + nav.dd[0].join(' / '));
      R(JSON.stringify(nav.dd[1]) === JSON.stringify(['City Tour', 'Cultural Experiences', 'K-pop', 'Beauty & Wellness', 'Education', 'Business & Industry']), '3.1', 'Programs: ' + nav.dd[1].join(' / '));
    } else R(nav.top.length === 5 && nav.dd.map(d => d.length).join() === '3,6', '3.1', 'ES menu: ' + nav.top.join(' / '));
    R(nav.quote.endsWith('#contact') && nav.logo === (lang === 'en' ? '/' : '/es/') && nav.fixed === 'fixed', '3.1', `${lang} logo→home, Contact button→form, fixed header (${nav.fixed})`);
    R(nav.lang.join('|').includes('EN') && nav.lang.join('|').includes('ES'), '3.1/6', `${lang} EN/ES switch present`);
    const noOurWork = await p.evaluate(() => !/our work/i.test(document.querySelector('header').innerText));
    R(noOurWork, '3.1', 'no "Our Work" menu');
    // 3.2 hero
    const hero = await p.evaluate(() => { const h = document.querySelector('.hero'); return { slogan: /Memories on\s+the Waves/i.test(h.innerText), img: !!h.querySelector('img'), btns: [...h.querySelectorAll('.btn')].map(a => a.getAttribute('href')) }; });
    R(hero.slogan && hero.img && hero.btns.length === 2 && hero.btns[1] === '#contact', '3.2', `${lang} hero: slogan, image, intro, Explore Programs(${hero.btns[0]}), Request a Quote(${hero.btns[1]})`);
    // 3.4 services
    const svc = await p.evaluate(() => [...document.querySelectorAll('.service-group')].map(g => [...g.querySelectorAll('.service-tile')].map(t => ({ n: t.querySelector('strong').innerText, icon: !!t.querySelector('svg'), desc: !!t.querySelector('.tile-desc').innerText, link: t.getAttribute('href') }))));
    R(svc.length === 2 && svc.every(g => g.length === 3 && g.every(t => t.icon && t.desc && t.link)), '3.4', `${lang} services: 2 groups × 3 (icon + description + detail link)`);
    // 3.5 key programs
    const kp = await p.evaluate(() => ({ names: [...document.querySelectorAll('.program-card h3')].map(h => h.innerText), cols: getComputedStyle(document.querySelector('.program-grid')).gridTemplateColumns.split(' ').length,
      parts: [...document.querySelectorAll('.program-card')].every(c => c.querySelector('img') && c.querySelector('p') && c.querySelector('.more')) }));
    R(kp.names.length === 4 && kp.cols === 2 && kp.parts, '3.5', `${lang} Key Programs 2×2 on PC: ${kp.names.join(' / ')}`);
    // 3.7 footer
    const ft = await p.evaluate(() => { const f = document.querySelector('.site-footer'); const t = f.innerText; return {
      slogan: /Memories on the Waves/.test(t), logo: !!f.querySelector('img[alt="Tour Onda"]'), dl: [...f.querySelectorAll('.company-lines li')].length, links: [...f.querySelectorAll('a')].map(a => a.getAttribute('href')),
      mail: t.includes('founder@touronda.com'), insta: /instagram|newsletter|subscribe|suscrib/i.test(t) || !!f.querySelector('input[type=email]'), wa: /wa\.me|whatsapp/i.test(f.innerHTML) }; });
    R(ft.slogan && ft.logo && ft.dl === 3 && !ft.mail, '3.7', `${lang} footer: brand + slogan, company info (3 lines, owner feedback #35); e-mail removed from footer (Ver1.1 #6)`);
    R(ft.links.filter(h => /terms|privacy|payment|terminos|privacidad|pagos/.test(h)).length === 3, '3.7', `${lang} footer: exactly 3 policy links`);
    R(ft.links.some(h => /work-with-us|trabaja/.test(h)), '3.7', `${lang} footer: Work With Us`);
    R(!ft.insta && !ft.wa, '3.7', `${lang} footer: no Instagram / newsletter / WhatsApp`);
  }
  // WhatsApp only inside #contact, no floating button — all pages
  const sm = await (await fetch(B + '/sitemap.xml')).text(); const paths = [...sm.matchAll(/<loc>https:\/\/touronda\.com([^<]*)<\/loc>/g)].map(m => m[1]).filter(x => !/(profile|solution|operations|coordination|collection)$/.test(x)).concat(['/terms/','/privacy/','/payment-cancellation/','/es/terminos/','/es/privacidad/','/es/pagos-y-cancelaciones/','/404.html']).filter((x, i, a) => a.indexOf(x) === i);
  let waBad = [], fixedBad = [], titles = {}, descs = {};
  for (const path of paths) {
    await p.goto(B + path);
    const r = await p.evaluate(() => ({ wa: [...document.querySelectorAll('a[href*="wa.me"], a[href*="whatsapp"]')].filter(a => !a.closest('#contact')).length,
      fixed: [...document.querySelectorAll('body *')].filter(e => getComputedStyle(e).position === 'fixed' && !e.closest('.site-header') && !e.closest('#mobile-panel') && !e.classList.contains('skip-link')).length,
      t: document.title, d: document.querySelector('meta[name=description]').content }));
    if (r.wa) waBad.push(path); if (r.fixed) fixedBad.push(path);
    (titles[r.t] = titles[r.t] || []).push(path); (descs[r.d] = descs[r.d] || []).push(path);
  }
  R(!waBad.length, '3.7', `WhatsApp only in Contact area (${paths.length} pages checked) ${waBad.join(' ')}`);
  R(!fixedBad.length, '3.7', `no floating buttons ${fixedBad.join(' ')}`);
  const dupT = Object.entries(titles).filter(([, v]) => v.length > 1), dupD = Object.entries(descs).filter(([, v]) => v.length > 1);
  R(!dupT.length && !dupD.length, '8', `unique title & description per page ${dupT.map(x => x[1].join(',')).join(' ')} ${dupD.map(x => x[1].join(',')).join(' ')}`);
  // 6. Spanish pages: English leftovers
  const esPaths = paths.filter(x => x.startsWith('/es/'));
  const allow = /Memories on|the Waves|Tour Onda|TOUR ONDA|founder@|Carlos R\. Lee|K-pop|MICE|B2B|FIT|Seoul Sky|Lotte World|DMZ|EN|ES|Company Profile|FIT Travel Solution|Group Tour Operations|Korea Visit Coordination|Programs Collection|PDF|Work With Us|To be provided|Por confirmar/;
  const eng = /\b(the|and|with|for|your|our|we|you|of|to|in|is|are|from|learn|more|view|details|request|quote|send|inquiry|about)\b/i;
  const leftovers = [];
  for (const path of esPaths) {
    await p.goto(B + path);
    const lines = await p.evaluate(() => document.querySelector('main').innerText.split('\n').concat(document.querySelector('header').innerText.split('\n'), document.querySelector('footer').innerText.split('\n')).map(s => s.trim()).filter(s => s.length > 2));
    for (const l of lines) { const stripped = l.replace(/Memories on the Waves\.?/g, ''); if (/[가-힣]/.test(l)) continue; /* owner's Korean text (Careers page) */ if (eng.test(stripped) && !/\b(el|la|los|las|de|del|y|en|para|con|su|sus|un|una)\b/i.test(stripped) && !allow.test(l)) leftovers.push(`${path}: "${l.slice(0, 80)}"`); }
  }
  R(!leftovers.length, '6', `Spanish pages fully translated${leftovers.length ? ' — leftovers:\n      ' + [...new Set(leftovers)].join('\n      ') : ''}`);
  // 8. keywords
  const kw = [['/', 'South Korea DMC'], ['/', 'Inbound Travel Agency'], ['/b2b/group-tour/', 'Ground Operator'], ['/b2b/educational-travel/', 'Educational Tours'],
    ['/es/', 'DMC'], ['/es/', 'agencia receptiva en Corea del Sur'], ['/es/b2b/viajes-educativos/', 'Viajes educativos a Corea del Sur']];
  for (const [path, k] of kw) { await p.goto(B + path); const t = await p.evaluate(() => document.title + ' ' + document.querySelector('meta[name=description]').content + ' ' + document.body.innerText); R(t.toLowerCase().includes(k.toLowerCase()), '8', `keyword "${k}" on ${path}`); }
  await ctx.close();
  // 9. mobile / tablet: horizontal overflow + touch targets
  for (const [dev, opts] of [['iPhone SE', devices['iPhone SE']], ['iPhone 13', devices['iPhone 13']], ['iPad', devices['iPad (gen 7)']], ['Galaxy S9+', devices['Galaxy S9+']]]) {
    const c = await b.newContext(opts); const q = await c.newPage(); const over = [], small = [];
    for (const path of paths) {
      await q.goto(B + path);
      const r = await q.evaluate(() => ({ over: document.documentElement.scrollWidth > window.innerWidth + 1,
        small: [...document.querySelectorAll('.btn, .menu-toggle, .m-nav a, .m-nav button, .input, .select, .check, .lang-switch > a, .chip-nav a')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.height < 40; }).map(e => e.className || e.tagName).slice(0, 3) }));
      if (r.over) over.push(path); if (r.small.length) small.push(path + ':' + r.small.join(','));
    }
    R(!over.length, '9', `${dev}: no horizontal scroll on ${paths.length} pages ${over.join(' ')}`);
    R(!small.length, '9', `${dev}: buttons/inputs ≥ 40px tall ${small.slice(0, 4).join(' ')}`);
    await c.close();
  }
  console.log(out.join('\n')); console.log(`\n${out.filter(x => x.startsWith('PASS')).length} pass, ${out.filter(x => x.startsWith('FAIL')).length} fail`);
  await b.close();
})();
