// Inquiry form behaviour test with Formspree mocked (no real e-mail is sent).
const { chromium, devices } = require('playwright');
const BASE = process.env.BASE || 'http://127.0.0.1:8000';
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log('  ✓', m); } else { fail++; console.log('  ✗', m); } };
(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ ...devices['iPhone 13'] });
  let posted = null, mode = 'ok';
  await ctx.route('https://formspree.io/**', async r => {
    posted = r.request().postData();
    r.fulfill(mode === 'ok' ? { status: 200, contentType: 'application/json', body: '{"ok":true}' } : { status: 500, body: '{}' });
  });
  // The local server does not send site/_headers; add its Content-Security-Policy so the test runs under the real policy.
  const csp = (require('fs').readFileSync(__dirname + '/../site/_headers', 'utf8').match(/Content-Security-Policy:\s*(.+)/) || [])[1];
  if (csp && BASE.startsWith('http://127.0.0.1')) await ctx.route(BASE + '/**', async r => {
    try { const res = await r.fetch(); await r.fulfill({ response: res, headers: { ...res.headers(), 'content-security-policy': csp.replace(/;\s*upgrade-insecure-requests/, '') } }); }
    catch (e) { /* browser already closing */ }
  });
  const p = await ctx.newPage();
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  p.on('console', m => { if (/Content Security Policy/.test(m.text())) errors.push(m.text()); });

  console.log('1. URL parameter preselect');
  for (const t of ['fit', 'group', 'b2b', 'program', 'other']) {
    await p.goto(`${BASE}/?inquiry=${t}#contact`);
    ok(await p.inputValue('#inquiryType') === t && await p.isVisible(`#fields-${t}`), `?inquiry=${t} selects type and shows fields`);
  }
  await p.goto(`${BASE}/es/?inquiry=program&program=K-pop+Dance#contact`);
  ok(await p.inputValue('[name=program_name]') === 'K-pop Dance', 'ES page: ?program= pre-fills program name');
  await p.goto(`${BASE}/?inquiry=hack#contact`);
  ok(await p.inputValue('#inquiryType') === '', 'unknown inquiry value is ignored');

  console.log('2. Validation');
  await p.goto(`${BASE}/#contact`);
  await p.click('.form-submit');
  ok(await p.locator('.field.has-error').count() >= 3, 'empty submit shows errors (name, email, type)');
  ok(posted === null, 'nothing sent while invalid');
  await p.fill('#f-name', 'QA Test'); await p.fill('#f-email', 'not-an-email');
  await p.selectOption('#inquiryType', 'group');
  await p.click('.form-submit');
  ok(await p.locator('#f-email').getAttribute('aria-invalid') === 'true', 'invalid email flagged');
  ok(await p.locator('#group-guests').getAttribute('aria-invalid') === 'true', 'group required field flagged');
  ok(await p.locator('#fit-guests').isDisabled(), 'hidden FIT fields are disabled (not submitted)');

  console.log('3. Dates');
  await p.fill('#group-start', '2027-05-10'); await p.fill('#group-end', '2027-05-01');
  await p.click('.form-submit');
  ok(await p.locator('#group-end').getAttribute('aria-invalid') === 'true', 'end date before start date rejected');
  await p.check('#group-no-date');
  ok(await p.locator('#group-start').isDisabled() && await p.inputValue('#group-start') === '', '"date not decided" clears and disables dates');

  console.log('4. Successful submit (group)');
  await p.fill('#f-email', 'qa@example.com');
  await p.fill('#group-guests', '25'); await p.fill('#group-nationality', 'Mexican'); await p.fill('#group-guide', 'Spanish');
  await p.selectOption('#group-transfer', { index: 1 });
  await p.fill('#group-interests', 'Palaces, K-pop, DMZ');
  await p.click('.form-submit');
  await p.waitForSelector('#formSuccess.active', { timeout: 5000 }).catch(() => {});
  ok(await p.isVisible('#formSuccess'), 'success message shown');
  const fields = new Set([...(posted || '').matchAll(/name="([^"]+)"/g)].map(m => m[1]));
  for (const f of ['name', 'email', 'inquiry_type', '_subject', 'language', 'page_url', '_gotcha', 'group_number_of_guests', 'group_nationality', 'group_date_not_decided', 'group_guide_language', 'group_transfer_service', 'group_interests_must_visit_places'])
    ok(fields.has(f), `posted field: ${f}`);
  ok(!fields.has('fit_number_of_guests') && !fields.has('group_tour_start_date'), 'disabled fields not posted');
  ok(/Group Tour Quotation \[EN\]/.test(posted), 'subject contains type and language');

  console.log('5. Failed submit (server error)');
  mode = 'error'; posted = null;
  await p.goto(`${BASE}/es/?inquiry=other#contact`);
  await p.fill('#f-name', 'QA'); await p.fill('#f-email', 'qa@example.com'); await p.fill('#other-message', 'Hola');
  await p.click('.form-submit');
  await p.waitForSelector('#formError.active', { timeout: 5000 }).catch(() => {});
  ok(await p.isVisible('#formError'), 'error message shown (ES)');
  ok(await p.isVisible('#formBody'), 'form stays visible for retry');
  ok(/Otro[^\[]*\[ES\]/.test(posted || ''), 'Spanish subject label sent');
  ok(await p.textContent('.form-submit span') === 'Enviar consulta', 'button label restored');

  console.log('6. Mobile menu & language switch');
  await p.goto(`${BASE}/b2b/educational-travel/`);
  await p.click('.menu-toggle');
  ok(await p.waitForSelector('#mobile-panel .m-lang', { state: 'visible', timeout: 3000 }).then(() => true, () => false), 'menu opens');
  await p.click('#mobile-panel .m-lang a[hreflang=es]');
  ok(p.url().endsWith('/es/b2b/viajes-educativos/'), 'ES switch keeps the same page');
  ok(errors.length === 0, 'no JavaScript errors ' + (errors.join('; ')));
  console.log(`\n${pass} passed, ${fail} failed`);
  await b.close(); process.exit(fail ? 1 : 0);
})();
