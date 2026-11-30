/* Shared behavior for the public site. Each document is single-language:
   Persian pages live at the root, English pages under /en/. */
(function () {
  'use strict';

  var root = document.documentElement;
  var locked = root.getAttribute('data-lang-locked') === 'en';
  var params = null;
  try { params = new URLSearchParams(window.location.search); } catch (e) {}
  var requested = params ? params.get('lang') : null;

  // Legacy bilingual links. A query string must never create a second
  // address for the same document: ?lang=en goes to the real English page,
  // ?lang=fa on /en/ returns to the Persian page, and a stray ?lang=fa on a
  // Persian page is removed from the address bar.
  if (requested === 'en' && !locked) {
    var path = window.location.pathname;
    var target = path === '/' ? '/en/' : '/en' + path;
    if (path === '/resume.html') target = '/resume/en/';
    if (path === '/404.html') target = '/en/';
    window.location.replace(target + window.location.hash);
    return;
  }
  if (requested === 'fa' && locked) {
    var fa = window.location.pathname.replace(/^\/en(?=\/|$)/, '') || '/';
    window.location.replace(fa + window.location.hash);
    return;
  }
  if (requested === 'fa' && window.history && window.history.replaceState) {
    try {
      var clean = new URL(window.location.href);
      clean.searchParams.delete('lang');
      var query = clean.searchParams.toString();
      window.history.replaceState({}, '', clean.pathname + (query ? '?' + query : '') + clean.hash);
    } catch (e) {}
  }

  // The menu is a native <details>, so it opens without JavaScript. These
  // listeners only add the expected conveniences: Escape closes and returns
  // focus to the trigger, an outside click closes it, and following a link
  // closes it so the next page never shows a stale open panel.
  var menu = document.getElementById('navMenu');
  var menuSummary = menu ? menu.querySelector('summary') : null;
  if (menu && menuSummary) {
    var syncMenu = function () {
      menuSummary.setAttribute('aria-expanded', menu.open ? 'true' : 'false');
    };
    menu.addEventListener('toggle', syncMenu);
    syncMenu();
    menu.querySelectorAll('.nav-menu-panel a').forEach(function (a) {
      a.addEventListener('click', function () { menu.open = false; });
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && menu.open) {
        event.preventDefault();
        menu.open = false;
        menuSummary.focus();
      }
    });
    document.addEventListener('click', function (event) {
      if (menu.open && !menu.contains(event.target)) menu.open = false;
    });
  }

  var nav = document.getElementById('nav');
  if (nav) {
    var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 40); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  var current = (window.location.pathname.split('/').pop() || 'index.html').toLowerCase();
  document.querySelectorAll('.nav-menu-panel a').forEach(function (a) {
    var path = (a.getAttribute('href') || '').split('?')[0].split('#')[0];
    var file = (path.split('/').pop() || '').toLowerCase();
    if (!file) file = path === '/' || path === '/en/' ? 'index.html' : '';
    if (file && file === current) {
      a.classList.add('active');
      a.setAttribute('aria-current', 'page');
    }
  });
})();
