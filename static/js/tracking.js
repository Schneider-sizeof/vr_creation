/**
 * VR Creation — conversion events pushed to the GTM dataLayer.
 *
 * Events: click_whatsapp, click_phone, click_email, view_portfolio,
 *         start_virtual_tour, request_quote, generate_lead.
 * No personal data is ever pushed (no name / email / phone / message).
 * Whether GA4 actually stores anything is governed by Consent Mode
 * (defaults "denied", see base.html + cookies.js) and by the GTM container.
 */
(function () {
  'use strict';
  var w = window, d = document;
  w.dataLayer = w.dataLayer || [];
  var body = d.body;
  var ctx = {
    page_language: d.documentElement.lang || '',
    page_type: (body && body.dataset.pageType) || ''
  };

  function push(event, params) {
    var payload = { event: event };
    for (var k in ctx) if (ctx[k]) payload[k] = ctx[k];
    if (params) for (var p in params) if (params[p] !== undefined && params[p] !== '') payload[p] = params[p];
    w.dataLayer.push(payload);
  }
  w.vrTrack = push;

  function placement(el) {
    var zone = el.closest('[data-track-zone]');
    if (zone) return zone.getAttribute('data-track-zone');
    if (el.closest('header')) return 'header';
    if (el.closest('footer')) return 'footer';
    if (el.closest('#floating-quick-controls')) return 'floating_button';
    return 'content';
  }

  // --- Clicks (delegated) -------------------------------------------------
  d.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a, button');
    if (!a) return;
    var href = a.getAttribute('href') || '';
    var where = placement(a);

    if (/^https?:\/\/(api\.whatsapp\.com|wa\.me|web\.whatsapp\.com)\//i.test(href)) {
      push('click_whatsapp', { link_placement: where });
      return;
    }
    if (/^tel:/i.test(href)) {
      push('click_phone', { link_placement: where });
      return;
    }
    if (/^mailto:/i.test(href)) {
      push('click_email', { link_placement: where });
      return;
    }
    if (a.hasAttribute('data-track-quote') || /\/contact\/(\?|$)/.test(href)) {
      push('request_quote', { link_placement: where, cta_label: (a.getAttribute('data-track-quote') || '').slice(0, 60) });
      return;
    }
    if (a.hasAttribute('data-virtual-tour')) {
      push('start_virtual_tour', { tour_name: a.getAttribute('data-virtual-tour') || '' });
    }
  }, { passive: true });


  // --- Lead attribution ------------------------------------------------------
  // First page of the visit + external referrer + UTM, kept in sessionStorage
  // (tab only, cleared when closed) and ONLY if analytics consent is granted.
  // Copied into the hidden fields of the contact form; nothing is sent to
  // third parties. Without consent the server still records the same-site
  // CTA page and the UTM parameters of the contact URL itself.
  var ATTR_KEY = 'vr_attr';
  var UTM = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  function analyticsConsent() {
    var m = d.cookie.match(/(?:^|;\s*)cookie_consent=([^;]+)/);
    if (!m) return false;
    try { return !!JSON.parse(decodeURIComponent(m[1])).analytics; } catch (e) { return false; }
  }
  function readAttr() {
    try { return JSON.parse(w.sessionStorage.getItem(ATTR_KEY) || 'null'); } catch (e) { return null; }
  }
  function captureAttr() {
    if (!analyticsConsent() || readAttr()) return;
    var params = new URLSearchParams(w.location.search), attr = { landing_page: w.location.pathname };
    UTM.forEach(function (k) { if (params.get(k)) attr[k] = params.get(k).slice(0, 150); });
    var ref = d.referrer;
    if (ref) {
      try { if (new URL(ref).host !== w.location.host) attr.referrer = ref.split('?')[0].slice(0, 500); } catch (e) { /* ignore */ }
    }
    try { w.sessionStorage.setItem(ATTR_KEY, JSON.stringify(attr)); } catch (e) { /* storage disabled */ }
  }
  captureAttr();
  w.addEventListener('vr:consent', captureAttr);
  var attr = readAttr();
  if (attr) {
    d.querySelectorAll('input[data-attribution]').forEach(function (input) {
      var key = input.getAttribute('data-attribution');
      if (!input.value && attr[key]) input.value = attr[key];
    });
  }

  // --- Page-level events ----------------------------------------------------
  if (body && body.dataset.portfolioItem) {
    push('view_portfolio', { portfolio_item: body.dataset.portfolioItem });
  }

  // generate_lead: rendered by the server ONLY on the confirmation page
  // displayed right after a successful, validated form submission.
  var lead = d.getElementById('vr-lead-event');
  if (lead) {
    try {
      var data = JSON.parse(lead.textContent || '{}');
      push('generate_lead', data);
    } catch (err) { /* ignore */ }
  }

  // --- Virtual tours: first interaction with a 360° viewer or tour iframe ----
  function onFirstInteraction(el, name) {
    var fired = false;
    function fire() {
      if (fired) return;
      fired = true;
      push('start_virtual_tour', { tour_name: name });
    }
    ['pointerdown', 'touchstart', 'keydown'].forEach(function (ev) {
      el.addEventListener(ev, fire, { once: true, passive: true });
    });
  }
  d.querySelectorAll('[data-virtual-tour-viewer]').forEach(function (el) {
    onFirstInteraction(el, el.getAttribute('data-virtual-tour-viewer') || '');
  });
  // iframes do not bubble events: detect focus moving into the iframe
  var tourFrames = d.querySelectorAll('iframe[data-virtual-tour-frame]');
  if (tourFrames.length) {
    w.addEventListener('blur', function () {
      setTimeout(function () {
        var el = d.activeElement;
        if (el && el.hasAttribute && el.hasAttribute('data-virtual-tour-frame') && !el.dataset.tracked) {
          el.dataset.tracked = '1';
          push('start_virtual_tour', { tour_name: el.getAttribute('data-virtual-tour-frame') || '' });
        }
      }, 0);
    });
  }
})();
