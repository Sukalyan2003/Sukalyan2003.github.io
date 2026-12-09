/* The Record - all of the site's JavaScript.
 *
 * Four jobs, all progressive enhancement:
 *   1. Theme toggle cycling Paper (light), Press (dark) and Classic.
 *   2. Tap-to-reveal on the portrait, because touch devices have no hover.
 *   3. Marking the current section in the contents strip while scrolling.
 *   4. Folder links resolving to index.html when a page is opened from disk.
 *
 * The page is fully readable with this file blocked. Nothing here renders
 * content; the FOUC guard that applies a stored theme before first paint is
 * inline in <head>, not in this deferred file.
 */
(function () {
  'use strict';

  var STORAGE_KEY = 'the-record-theme';
  var root = document.documentElement;

  /* ---------------------------------------------------------------- theme */
  var toggle = document.getElementById('theme-toggle');

  function systemPrefersDark() {
    return window.matchMedia &&
      window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  /* Three looks over the same pages: Paper (light), Press (dark) and
     Classic, the original blue-and-white design. Paper and Press follow the
     OS until the visitor chooses; Classic is only ever an explicit choice. */
  var THEMES = ['light', 'dark', 'classic'];
  var NAMES = { light: 'Paper', dark: 'Press', classic: 'Classic' };
  var DESCRIPTIONS = { light: 'Paper (light)', dark: 'Press (dark)', classic: 'Classic' };

  function currentTheme() {
    var stored = root.dataset.theme;
    if (THEMES.indexOf(stored) >= 0) return stored;
    return systemPrefersDark() ? 'dark' : 'light';
  }

  function nextTheme(theme) {
    return THEMES[(THEMES.indexOf(theme) + 1) % THEMES.length];
  }

  function paint(theme) {
    var label = toggle.querySelector('[data-theme-label]');
    var next = nextTheme(theme);
    if (label) label.textContent = NAMES[theme];
    toggle.removeAttribute('aria-pressed');
    toggle.dataset.currentTheme = theme;
    toggle.setAttribute('aria-label', 'Theme: ' + DESCRIPTIONS[theme] + '. Switch to ' + NAMES[next] + '.');
    toggle.title = 'Switch to ' + NAMES[next];
  }

  if (toggle) {
    paint(currentTheme());

    toggle.addEventListener('click', function () {
      var next = nextTheme(currentTheme());
      root.dataset.theme = next;
      paint(next);
      try {
        localStorage.setItem(STORAGE_KEY, next);
      } catch (err) {
        /* Private mode or blocked storage: the choice just won't persist. */
      }
    });

    // If the visitor has never chosen explicitly, follow the OS if it changes.
    if (window.matchMedia) {
      var query = window.matchMedia('(prefers-color-scheme: dark)');
      var onChange = function () {
        var stored = null;
        try {
          stored = localStorage.getItem(STORAGE_KEY);
        } catch (err) { /* ignore */ }
        if (!stored) {
          delete root.dataset.theme;
          paint(currentTheme());
        }
      };
      if (query.addEventListener) query.addEventListener('change', onChange);
      else if (query.addListener) query.addListener(onChange);
    }
  }

  /* -------------------------------------------------------------- contents */
  /* Marks which section the reader is in. Without this the strip is still a
     working set of anchors, which is why nothing here renders content. */
  var marks = [].slice.call(document.querySelectorAll('.contents__list a[href^="#"]'));
  if (marks.length && 'IntersectionObserver' in window) {
    var byId = {};
    var targets = [];
    marks.forEach(function (link) {
      var section = document.getElementById(link.getAttribute('href').slice(1));
      if (section) {
        byId[section.id] = link;
        targets.push(section);
      }
    });

    var visible = {};
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        visible[entry.target.id] = entry.isIntersecting;
      });
      var current = null;
      targets.forEach(function (section) {
        if (visible[section.id]) current = current || section.id;
      });
      marks.forEach(function (link) {
        link.classList.remove('is-current');
      });
      if (current && byId[current]) byId[current].classList.add('is-current');
    }, { rootMargin: '-60px 0px -55% 0px' });

    targets.forEach(function (section) {
      observer.observe(section);
    });
  }

  /* ------------------------------------------------------------- file:// */
  /* Pages link to folders ("blog/", "../slug/") the way a web server expects.
     Opened straight from disk there is no server to add index.html, so do it
     here. Has no effect when the site is served over http(s). */
  if (location.protocol === 'file:') {
    document.addEventListener('click', function (event) {
      var link = event.target.closest && event.target.closest('a[href]');
      if (!link || event.defaultPrevented || event.button !== 0 ||
          event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      var url = new URL(link.href);
      if (url.protocol !== 'file:' || url.pathname.slice(-1) !== '/') return;
      event.preventDefault();
      url.pathname += 'index.html';
      location.href = url.href;
    });
  }

  /* -------------------------------------------------------------- portrait */
  var portrait = document.querySelector('.portrait');
  if (portrait && !portrait.hasAttribute('role') && window.matchMedia && !window.matchMedia('(hover: hover)').matches) {
    portrait.addEventListener('click', function () {
      portrait.classList.toggle('is-revealed');
    });
  }
})();
