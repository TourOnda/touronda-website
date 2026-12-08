/* Tour Onda — site script (no dependencies)
   1) Header: scroll state, desktop dropdowns, mobile menu
   2) Programs page: active chip while scrolling
   3) Inquiry form (Formspree): same field names and behavior as the previous site
      - fields change by inquiry type, start/end dates, "date not decided"
      - required-field validation, success / error messages
      - ?inquiry=fit|group|b2b|program|other preselects the type
      - ?program=Name pre-fills "Program Name" (program inquiries)
*/
(function () {
  'use strict';
  var body = document.body;

  /* ---------- 1. Header ---------- */
  var header = document.querySelector('.site-header');
  function onScroll() { if (header) header.classList.toggle('is-scrolled', window.scrollY > 8); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Desktop dropdowns (click/keyboard; hover handled in CSS)
  var navItems = document.querySelectorAll('.main-nav .nav-item.has-dropdown');
  function closeAll(except) {
    navItems.forEach(function (item) {
      if (item === except) return;
      item.classList.remove('is-open');
      var b = item.querySelector('.nav-toggle'); if (b) b.setAttribute('aria-expanded', 'false');
    });
  }
  navItems.forEach(function (item) {
    var btn = item.querySelector('.nav-toggle');
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var open = !item.classList.contains('is-open');
      closeAll(item);
      item.classList.toggle('is-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    item.addEventListener('focusout', function (e) {
      if (!item.contains(e.relatedTarget)) { item.classList.remove('is-open'); btn.setAttribute('aria-expanded', 'false'); }
    });
  });
  document.addEventListener('click', function () { closeAll(null); });

  // Mobile menu
  var menuBtn = document.querySelector('.menu-toggle');
  var panel = document.getElementById('mobile-panel');
  function setMenu(open) {
    body.classList.toggle('menu-open', open);
    if (menuBtn) {
      menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      menuBtn.setAttribute('aria-label', open ? menuBtn.dataset.labelClose : menuBtn.dataset.labelOpen);
    }
    if (panel) panel.setAttribute('aria-hidden', open ? 'false' : 'true');
  }
  if (menuBtn && panel) {
    menuBtn.addEventListener('click', function () { setMenu(!body.classList.contains('menu-open')); });
    panel.querySelectorAll('a').forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    panel.querySelectorAll('.m-nav button[aria-controls]').forEach(function (b) {
      b.addEventListener('click', function () {
        var sub = document.getElementById(b.getAttribute('aria-controls'));
        var open = b.getAttribute('aria-expanded') !== 'true';
        b.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (sub) sub.hidden = !open;
      });
    });
    window.addEventListener('resize', function () { if (window.innerWidth > 1180) setMenu(false); });
  }
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (body.classList.contains('menu-open')) { setMenu(false); if (menuBtn) menuBtn.focus(); }
    closeAll(null);
  });

  /* ---------- 2. Programs page chip highlight ---------- */
  var chips = document.querySelectorAll('.chip-nav a[href^="#"]');
  if (chips.length && 'IntersectionObserver' in window) {
    var byId = {};
    chips.forEach(function (c) { byId[c.getAttribute('href').slice(1)] = c; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        chips.forEach(function (c) { c.classList.remove('is-active'); });
        var c = byId[en.target.id];
        if (c) { c.classList.add('is-active'); c.scrollIntoView({ block: 'nearest', inline: 'center' }); }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(byId).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
  }

  /* chip bar: show a fade on the side that can still scroll */
  var chipNav = document.querySelector('.chip-nav'), chipList = chipNav && chipNav.querySelector('ul');
  if (chipList) {
    var edge = function () {
      var max = chipList.scrollWidth - chipList.clientWidth;
      chipNav.classList.toggle('more-r', chipList.scrollLeft < max - 4);
      chipNav.classList.toggle('more-l', chipList.scrollLeft > 4);
    };
    chipList.addEventListener('scroll', edge, { passive: true });
    window.addEventListener('resize', edge);
    edge();
  }

  /* ---------- Programs page: one photo gallery per program ----------
     Arrows, dots, keyboard arrows and touch swipe. No autoplay.
     The photos are listed in tools/content.py (PROGRAMS["gallery"]). */
  document.querySelectorAll('[data-gallery]').forEach(function (gal) {
    var slides = gal.querySelectorAll('.pgallery-slide');
    // show a calm placeholder if a photo cannot be loaded
    slides.forEach(function (sl) {
      var img = sl.querySelector('img');
      if (!img) return;
      img.addEventListener('error', function () { sl.classList.add('is-broken'); });
      if (img.complete && img.naturalWidth === 0 && img.getAttribute('loading') !== 'lazy') sl.classList.add('is-broken');
    });
    if (slides.length < 2) return;
    var dots = gal.querySelectorAll('.pgallery-dots button'), i = 0, warmed = false;
    function warm() {   // start loading the other photos once the visitor shows interest
      if (warmed) return; warmed = true;
      slides.forEach(function (sl) { var im = sl.querySelector('img'); if (im) im.loading = 'eager'; });
    }
    function go(n) {
      warm();
      i = (n + slides.length) % slides.length;
      slides.forEach(function (sl, k) { sl.hidden = k !== i; });
      dots.forEach(function (d, k) { if (k === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
    }
    gal.querySelector('.pgallery-prev').addEventListener('click', function () { go(i - 1); });
    gal.querySelector('.pgallery-next').addEventListener('click', function () { go(i + 1); });
    dots.forEach(function (d, k) { d.addEventListener('click', function () { go(k); }); });
    gal.addEventListener('pointerenter', warm);
    gal.addEventListener('focusin', warm);
    gal.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); go(i - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); go(i + 1); }
    });
    var frame = gal.querySelector('.pgallery-frame'), x0 = null, y0 = null;   // swipe on touch screens
    frame.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; warm(); }, { passive: true });
    frame.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) go(dx < 0 ? i + 1 : i - 1);
    }, { passive: true });
  });

  /* ---------- Sections fade in while scrolling ---------- */
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var secs = document.querySelectorAll('main > section');
    if (secs.length > 1) {
      document.documentElement.classList.add('js-reveal');
      var ro = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); ro.unobserve(en.target); } });
      }, { rootMargin: '0px 0px -8% 0px' });
      secs.forEach(function (sec) { ro.observe(sec); });
    }
  }

  /* ---------- 3. Inquiry form ---------- */
  var form = document.getElementById('inquiryForm');
  if (!form) return;
  var typeSelect = document.getElementById('inquiryType');
  var submitBtn = form.querySelector('.form-submit');
  var successBox = document.getElementById('formSuccess');
  var errorBox = document.getElementById('formError');
  var formBody = document.getElementById('formBody');
  var t = form.dataset; // translated strings: data-sending, data-send, data-required, data-email, data-end-date

  function updateDynamicFieldState() {
    form.querySelectorAll('.dynamic-fields').forEach(function (section) {
      var active = section.classList.contains('active');
      section.querySelectorAll('input, select, textarea').forEach(function (field) {
        field.disabled = !active;
        if (field.type === 'checkbox') return;
        field.required = active && field.dataset.required === 'true';
      });
      // keep "date not decided" state when switching back
      var noDate = section.querySelector('input[data-no-date]');
      if (active && noDate && noDate.checked) toggleDates(noDate.dataset.noDate, true);
    });
  }

  function showFields(val) {
    form.querySelectorAll('.dynamic-fields').forEach(function (s) { s.classList.remove('active'); });
    if (val) { var target = document.getElementById('fields-' + val); if (target) target.classList.add('active'); }
    updateDynamicFieldState();
    clearErrors();
  }

  function toggleDates(prefix, disabled) {
    ['start', 'end'].forEach(function (id) {
      var el = document.getElementById(prefix + '-' + id);
      if (!el) return;
      el.disabled = disabled;
      el.required = !disabled && el.closest('.dynamic-fields').classList.contains('active') && el.dataset.required === 'true';
      if (disabled) { el.value = ''; setError(el, ''); }
    });
  }

  // dates (feedback #7, Ver1.1 #3): the visible field is always text in YYYY-MM-DD, whatever the browser language.
  // The calendar is our own, in the page language (English / Spanish) — the browser's built-in one follows the
  // computer's language (Korean on a Korean PC), so it is no longer used.
  var CAL_ICON = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>';
  var ES = (document.documentElement.lang || '').slice(0, 2) === 'es';
  var L10N = ES ? {
    months: ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'],
    days: ['lu', 'ma', 'mi', 'ju', 'vi', 'sá', 'do'], prev: 'Mes anterior', next: 'Mes siguiente', today: 'Hoy', clear: 'Borrar', close: 'Cerrar'
  } : {
    months: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
    days: ['Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa', 'Su'], prev: 'Previous month', next: 'Next month', today: 'Today', clear: 'Clear', close: 'Close'
  };
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function ymd(y, m, d) { return y + '-' + pad(m + 1) + '-' + pad(d); }
  var pop = null, popFor = null;
  function closeCal(refocus) {
    if (!pop) return;
    pop.remove(); pop = null;
    if (popFor) { popFor.btn.setAttribute('aria-expanded', 'false'); if (refocus) popFor.btn.focus(); }
    popFor = null;
  }
  function openCal(el, btn) {
    if (el.disabled) return;
    if (popFor && popFor.el === el) { closeCal(); return; }
    closeCal();
    var min = el.getAttribute('min') || '';
    var cur = /^\d{4}-\d{2}-\d{2}$/.test(el.value) ? el.value : (min || new Date().toISOString().slice(0, 10));
    var vy = +cur.slice(0, 4), vm = +cur.slice(5, 7) - 1, focusDay = +cur.slice(8, 10);
    pop = document.createElement('div'); pop.className = 'cal-pop'; pop.setAttribute('role', 'dialog');
    pop.setAttribute('aria-label', (el.labels && el.labels[0] ? el.labels[0].textContent.replace('*', '').trim() : ''));
    popFor = { el: el, btn: btn }; btn.setAttribute('aria-expanded', 'true');
    function render(focus) {
      var first = new Date(Date.UTC(vy, vm, 1)), lead = (first.getUTCDay() + 6) % 7, n = new Date(Date.UTC(vy, vm + 1, 0)).getUTCDate();
      var minMonth = min ? (+min.slice(0, 4)) * 12 + (+min.slice(5, 7) - 1) : -1, here = vy * 12 + vm;
      var h = '<div class="cal-head"><button type="button" class="cal-nav" data-nav="-1" aria-label="' + L10N.prev + '"' + (here <= minMonth ? ' disabled' : '') + '>&#8249;</button>'
        + '<span class="cal-title" aria-live="polite">' + L10N.months[vm] + ' ' + vy + '</span>'
        + '<button type="button" class="cal-nav" data-nav="1" aria-label="' + L10N.next + '">&#8250;</button></div><div class="cal-grid" role="grid">';
      L10N.days.forEach(function (d) { h += '<span class="cal-dow" aria-hidden="true">' + d + '</span>'; });
      for (var i = 0; i < lead; i++) h += '<span></span>';
      var todayS = new Date(); todayS.setMinutes(todayS.getMinutes() - todayS.getTimezoneOffset()); todayS = todayS.toISOString().slice(0, 10);
      for (var d = 1; d <= n; d++) {
        var v = ymd(vy, vm, d), off = min && v < min;
        h += '<button type="button" class="cal-day' + (v === el.value ? ' is-sel' : '') + (v === todayS ? ' is-today' : '') + '" data-v="' + v + '"'
          + (off ? ' disabled' : '') + ' tabindex="' + (d === focusDay ? '0' : '-1') + '" aria-label="' + (ES ? d + ' de ' + L10N.months[vm] + ' de ' + vy : L10N.months[vm] + ' ' + d + ', ' + vy) + '"'
          + (v === el.value ? ' aria-pressed="true"' : '') + '>' + d + '</button>';
      }
      h += '</div><div class="cal-foot"><button type="button" class="cal-link" data-act="clear">' + L10N.clear + '</button>'
        + '<button type="button" class="cal-link" data-act="today">' + L10N.today + '</button></div>';
      pop.innerHTML = h;
      if (focus) { var f = pop.querySelector('.cal-day[tabindex="0"]:not([disabled])') || pop.querySelector('.cal-day:not([disabled])'); if (f) f.focus(); }
    }
    function pick(v) {
      el.value = v;
      el.dispatchEvent(new Event('input', { bubbles: true }));
      el.dispatchEvent(new Event('change', { bubbles: true }));
      closeCal(true);
    }
    function move(months, focus) {
      vm += months; while (vm < 0) { vm += 12; vy--; } while (vm > 11) { vm -= 12; vy++; }
      focusDay = Math.min(focusDay, new Date(Date.UTC(vy, vm + 1, 0)).getUTCDate()); render(focus);
    }
    pop.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b || b.disabled) return;
      if (b.dataset.nav) move(+b.dataset.nav, false);
      else if (b.dataset.v) pick(b.dataset.v);
      else if (b.dataset.act === 'clear') pick('');
      else if (b.dataset.act === 'today') { var t0 = new Date(); t0.setMinutes(t0.getMinutes() - t0.getTimezoneOffset()); pick(t0.toISOString().slice(0, 10)); }
    });
    pop.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); closeCal(true); return; }
      var b = e.target.closest('.cal-day'); if (!b) return;
      var step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key];
      if (step === undefined) return;
      e.preventDefault();
      var d = new Date(b.dataset.v + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + step);
      var v = d.toISOString().slice(0, 10);
      if (min && v < min) return;
      if (d.getUTCMonth() !== vm || d.getUTCFullYear() !== vy) { focusDay = d.getUTCDate(); vy = d.getUTCFullYear(); vm = d.getUTCMonth(); render(true); }
      else { var nb = pop.querySelector('[data-v="' + v + '"]'); if (nb) { b.tabIndex = -1; nb.tabIndex = 0; nb.focus(); } }
    });
    el.closest('.date-wrap').appendChild(pop);
    render(false);
  }
  document.addEventListener('mousedown', function (e) { if (pop && !e.target.closest('.date-wrap')) closeCal(); });
  document.addEventListener('focusin', function (e) { if (pop && !e.target.closest('.date-wrap')) closeCal(); });
  form.querySelectorAll('input[data-date]').forEach(function (el) {
    var wrap = document.createElement('span'); wrap.className = 'date-wrap';
    el.parentNode.insertBefore(wrap, el); wrap.appendChild(el);
    var btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'date-btn'; btn.setAttribute('aria-label', t.calendar || 'Open calendar'); btn.innerHTML = CAL_ICON;
    btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-expanded', 'false');
    wrap.appendChild(btn);
    btn.addEventListener('click', function () { openCal(el, btn); if (pop) { var f = pop.querySelector('.cal-day[tabindex="0"]:not([disabled])'); if (f) f.focus(); } });
    el.addEventListener('click', function () { if (!popFor || popFor.el !== el) openCal(el, btn); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeCal(); });
    el.addEventListener('input', function () {   // typing 20261215 becomes 2026-12-15
      var d = el.value.replace(/\D/g, '').slice(0, 8);
      var v = d.slice(0, 4) + (d.length > 4 ? '-' + d.slice(4, 6) : '') + (d.length > 6 ? '-' + d.slice(6, 8) : '');
      if (v !== el.value) el.value = v;
    });
    new MutationObserver(function () { btn.disabled = el.disabled; if (el.disabled && popFor && popFor.el === el) closeCal(); }).observe(el, { attributes: true, attributeFilter: ['disabled'] });
    btn.disabled = el.disabled;
  });
  // dates: no past dates, end date not before start date
  var today = new Date(); today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
  var todayStr = today.toISOString().slice(0, 10);
  ['fit', 'group'].forEach(function (p) {
    var s = document.getElementById(p + '-start'), e = document.getElementById(p + '-end');
    if (s) s.setAttribute('min', todayStr);
    if (e) e.setAttribute('min', todayStr);
    if (s && e) s.addEventListener('change', function () {
      e.setAttribute('min', /^\d{4}-\d{2}-\d{2}$/.test(s.value) ? s.value : todayStr);
      if (e.value && s.value && e.value < s.value) e.value = '';
    });
  });

  if (typeSelect) typeSelect.addEventListener('change', function () { showFields(this.value); });
  form.querySelectorAll('input[data-no-date]').forEach(function (cb) {
    cb.addEventListener('change', function () { toggleDates(cb.dataset.noDate, cb.checked); });
  });

  // inline validation messages
  function fieldWrap(el) { return el.closest('.field'); }
  function setError(el, msg) {
    var wrap = fieldWrap(el); if (!wrap) return;
    var box = wrap.querySelector('.field-error');
    if (!box) { box = document.createElement('p'); box.className = 'field-error'; box.id = (el.id || el.name) + '-error'; wrap.appendChild(box); }
    wrap.classList.toggle('has-error', !!msg);
    box.textContent = msg || '';
    if (msg) { el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', box.id); }
    else { el.removeAttribute('aria-invalid'); }
  }
  function clearErrors() { form.querySelectorAll('.field.has-error').forEach(function (w) { w.classList.remove('has-error'); }); }
  function isRealDate(v) {   // YYYY-MM-DD and an existing calendar day
    if (!/^\d{4}-\d{2}-\d{2}$/.test(v)) return false;
    var d = new Date(v + 'T00:00:00Z');
    return !isNaN(d) && d.toISOString().slice(0, 10) === v;
  }
  function validate() {
    var first = null;
    form.querySelectorAll('input, select, textarea').forEach(function (el) {
      if (el.disabled || el.type === 'hidden' || el.classList.contains('hp-input') || el.closest('.cal-pop')) return;
      var msg = '';
      if (el.required && !String(el.value).trim()) msg = t.required;
      else if (el.type === 'email' && el.value && !el.checkValidity()) msg = t.email;
      else if (el.hasAttribute('data-date') && el.value && !isRealDate(el.value)) msg = t.dateFormat;
      else if (el.hasAttribute('data-date') && el.value && el.value < todayStr) msg = t.datePast;
      else if (el.id && /-end$/.test(el.id) && el.value) {
        var s = document.getElementById(el.id.replace(/-end$/, '-start'));
        if (s && s.value && el.value < s.value) msg = t.endDate;
      }
      setError(el, msg);
      if (msg && !first) first = el;
    });
    if (first) first.focus();
    return !first;
  }
  form.addEventListener('input', function (e) { if (fieldWrap(e.target) && fieldWrap(e.target).classList.contains('has-error')) setError(e.target, ''); });

  // URL parameters (?inquiry=fit#contact, ?inquiry=program&program=K-pop)
  function applyParams() {
    var params = new URLSearchParams(location.search);
    var inquiry = params.get('inquiry');
    var allowed = ['fit', 'group', 'b2b', 'program', 'other'];
    if (typeSelect && allowed.indexOf(inquiry) !== -1) { typeSelect.value = inquiry; showFields(inquiry); }
    var program = params.get('program');
    var programField = form.querySelector('[name="program_name"]');
    if (program && programField) programField.value = program.slice(0, 120);
  }
  updateDynamicFieldState();
  applyParams();

  // Same-page links such as "#contact" with data-inquiry (no reload)
  document.querySelectorAll('a[data-inquiry]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (typeSelect) { typeSelect.value = a.dataset.inquiry; showFields(a.dataset.inquiry); }
      var pf = form.querySelector('[name="program_name"]');
      if (a.dataset.program && pf) pf.value = a.dataset.program;
    });
  });

  function showMessage(type) {
    if (type === 'success') {
      formBody.hidden = true; errorBox.classList.remove('active');
      successBox.classList.add('active');
      successBox.setAttribute('tabindex', '-1'); successBox.focus();
    } else {
      errorBox.classList.add('active');
      errorBox.scrollIntoView({ block: 'center', behavior: 'smooth' });
    }
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    errorBox.classList.remove('active');
    if (!validate()) return;

    // subject line shows type + language, e.g. "New Tour Onda Website Inquiry — Group Tour Quotation [ES]"
    var subject = form.querySelector('[name="_subject"]');
    if (subject && typeSelect && typeSelect.value) {
      subject.value = subject.dataset.base + ' — ' + typeSelect.options[typeSelect.selectedIndex].text + ' [' + document.documentElement.lang.toUpperCase() + ']';
    }
    var pageField = form.querySelector('[name="page_url"]');
    if (pageField) pageField.value = location.href;

    submitBtn.disabled = true;
    var label = submitBtn.querySelector('span');
    label.textContent = t.sending;

    fetch(form.getAttribute('action'), {
      method: 'POST',
      body: new FormData(form),
      headers: { 'Accept': 'application/json' }
    }).then(function (response) {
      if (response.ok) {
        var sentType = typeSelect ? typeSelect.value : '';
        form.reset(); showFields('');
        // Google Analytics 4 conversion event (only if GA4 is installed)
        if (typeof window.gtag === 'function') window.gtag('event', 'generate_lead', { inquiry_type: sentType });
        showMessage('success');
      } else { showMessage('error'); }
    }).catch(function () { showMessage('error'); })
      .finally(function () { submitBtn.disabled = false; label.textContent = t.send; });
  });
})();
