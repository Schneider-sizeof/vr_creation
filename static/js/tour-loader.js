/**
 * On-demand loader for immersive content.
 *  - .js-panorama[data-src]      equirectangular image -> Pannellum viewer, initialised when
 *                                the container approaches the viewport (Pannellum JS/CSS are
 *                                only downloaded at that moment).
 *  - .js-tour-facade[data-iframe-src]  third-party tour (Matterport, Kuula…) -> iframe injected
 *                                on click only (no heavy iframe on page load).
 */
(function () {
  'use strict';
  var script = document.currentScript;
  var base = (script && script.getAttribute('data-pannellum-base')) || '/static/vendor/pannellum/';
  var cssHref = (script && script.getAttribute('data-pannellum-css')) || base + 'pannellum.css';
  var jsSrc = (script && script.getAttribute('data-pannellum-js')) || base + 'pannellum.js';
  var loading = null;

  function track(name) {
    if (window.vrTrack) window.vrTrack('start_virtual_tour', { tour_name: name || '' });
  }

  function loadPannellum() {
    if (window.pannellum) return Promise.resolve();
    if (loading) return loading;
    loading = new Promise(function (resolve, reject) {
      var l = document.createElement('link');
      l.rel = 'stylesheet'; l.href = cssHref;
      document.head.appendChild(l);
      var s = document.createElement('script');
      s.src = jsSrc; s.async = true;
      s.onload = function () { resolve(); };
      s.onerror = reject;
      document.head.appendChild(s);
    });
    return loading;
  }

  function initPanorama(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = '1';
    loadPannellum().then(function () {
      try {
        window.pannellum.viewer(el.id, {
          type: 'equirectangular',
          panorama: el.getAttribute('data-src'),
          title: el.getAttribute('data-title') || '',
          autoLoad: true,
          autoRotate: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : -1.5,
          compass: true, showZoomCtrl: true, showFullscreenCtrl: true,
          hfov: 100, minHfov: 50, maxHfov: 120
        });
        var fired = false;
        ['pointerdown', 'touchstart', 'keydown'].forEach(function (ev) {
          el.addEventListener(ev, function () {
            if (!fired) { fired = true; track(el.getAttribute('data-title')); }
          }, { passive: true });
        });
      } catch (e) {
        if (window.console) console.warn('Pannellum init error on ' + el.id, e);
      }
    });
  }

  var panoramas = document.querySelectorAll('.js-panorama[data-src]');
  if (panoramas.length) {
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) { io.unobserve(entry.target); initPanorama(entry.target); }
        });
      }, { rootMargin: '300px 0px' });
      panoramas.forEach(function (el) { io.observe(el); });
    } else {
      panoramas.forEach(initPanorama);
    }
  }

  document.querySelectorAll('.js-tour-facade[data-iframe-src]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var frame = document.createElement('iframe');
      frame.src = btn.getAttribute('data-iframe-src');
      frame.title = btn.getAttribute('data-title') || 'Visite virtuelle 360°';
      frame.className = 'absolute inset-0 w-full h-full';
      frame.setAttribute('allowfullscreen', '');
      frame.setAttribute('allow', 'fullscreen; xr-spatial-tracking; gyroscope; accelerometer');
      btn.parentNode.replaceChild(frame, btn);
      track(btn.getAttribute('data-title'));
    });
  });
})();
