/* Google Analytics 4 start-up (kept in a file so the Content-Security-Policy can forbid inline scripts).
   The measurement ID comes from GA4_ID in tools/site_config.py via the data-ga attribute. */
(function () {
  var id = document.currentScript && document.currentScript.getAttribute('data-ga');
  if (!id) return;
  window.dataLayer = window.dataLayer || [];
  window.gtag = function () { window.dataLayer.push(arguments); };
  window.gtag('js', new Date());
  window.gtag('config', id);
})();
