// Generates /site/files/*.pdf from the brochure pages (A4 landscape, print CSS of each page).
// Usage: python3 tools/serve.py &   (in another terminal)   then   node tools/make_pdfs.js
// Georgia is not available on Linux build machines, so the metric-compatible open font
// Gelasio is mapped to "Georgia" for rendering only (tools/pdf-fonts).
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const BASE = process.env.BASE || 'http://127.0.0.1:8000';
const FONTS = path.join(__dirname, 'pdf-fonts');
const DOCS = [
  ['company-profile.html', 'tour-onda-company-profile.pdf', 'Tour Onda — Company Profile'],
  ['fit-travel-solution.html', 'tour-onda-fit-travel-solution.pdf', 'Tour Onda — FIT Travel Solution'],
  ['group-tour-operations.html', 'tour-onda-group-tour-operations.pdf', 'Tour Onda — Group Tour Operations'],
  ['korea-visit-coordination.html', 'tour-onda-korea-visit-coordination.pdf', 'Tour Onda — Korea Visit Coordination'],
  ['programs-collection.html', 'tour-onda-programs-collection.pdf', 'Tour Onda — Programs Collection'],
];
const face = (w, s) => `@font-face{font-family:Georgia;font-weight:${w};font-style:${s};src:url(/__pdf-fonts/gelasio-latin-${w}-${s}.woff2) format("woff2")}`;
const css = [400, 500, 600, 700].flatMap(w => [face(w, 'normal'), face(w, 'italic')]).join('\n');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.route('**/__pdf-fonts/*', r => r.fulfill({ path: path.join(FONTS, path.basename(new URL(r.request().url()).pathname)), contentType: 'font/woff2' }));
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  for (const [html, pdf, title] of DOCS) {
    await page.goto(`${BASE}/${html}`, { waitUntil: 'networkidle' });
    await page.addStyleTag({ content: css });
    await page.emulateMedia({ media: 'print' });
    await page.evaluate(async (t) => {
      document.title = t;
      document.querySelectorAll('img[loading="lazy"]').forEach(i => { i.loading = 'eager'; });
      const imgs = Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; })));
      await Promise.race([Promise.all([imgs, document.fonts.ready]), new Promise(r => setTimeout(r, 15000))]);
    }, title);
    const out = path.join(__dirname, '..', 'site', 'files', pdf);
    await page.pdf({ path: out, printBackground: true, preferCSSPageSize: true });
    console.log(pdf, Math.round(fs.statSync(out).size / 1024) + ' KB');
  }
  await browser.close();
})();
