/* Progressive enhancements. The reading path and evidence are static HTML. */
(function () {
  'use strict';

  document.querySelectorAll('[data-enhance]').forEach(function (element) {
    element.hidden = false;
  });

  var nav = document.querySelector('.site-nav');
  if (nav) {
    var measureNav = function () {
      document.documentElement.style.setProperty('--site-nav-h', nav.offsetHeight + 'px');
    };
    measureNav();
    if ('ResizeObserver' in window) new ResizeObserver(measureNav).observe(nav);
    else window.addEventListener('resize', measureNav);
  }

  var portrait = document.querySelector('.portrait[role="button"]');
  if (portrait) {
    var revealPortrait = function () {
      var revealed = portrait.classList.toggle('is-revealed');
      portrait.setAttribute('aria-pressed', String(revealed));
    };
    // Pointer and keyboard use the same state; hover remains a CSS enhancement.
    portrait.addEventListener('keydown', function (event) {
      if (event.key === 'Enter' || event.key === ' ') {
        event.preventDefault();
        revealPortrait();
      }
    });
    portrait.addEventListener('click', revealPortrait);
  }

  var filters = document.querySelector('.work-filters');
  if (filters) {
    var entries = Array.from(document.querySelectorAll('.work-list .work-entry'));
    var counter = document.querySelector('[data-filter-count]');
    filters.addEventListener('click', function (event) {
      var button = event.target.closest('[data-filter]');
      if (!button) return;
      var selected = button.dataset.filter;
      filters.querySelectorAll('button').forEach(function (item) {
        item.setAttribute('aria-pressed', String(item === button));
      });
      var count = 0;
      entries.forEach(function (entry) {
        entry.hidden = selected !== 'all' && entry.dataset.category !== selected;
        if (!entry.hidden) count += 1;
      });
      counter.textContent = count + (count === 1 ? ' project' : ' projects');
      document.querySelector('[data-work-empty]').hidden = count > 0;
    });
  }

  var windowDemo = document.querySelector('[data-demo="window"]');
  if (windowDemo) {
    var start = windowDemo.querySelector('input');
    var windowOutput = windowDemo.querySelector('output');
    var region = windowDemo.querySelector('[data-window-region]');
    var description = windowDemo.querySelector('desc');
    var updateWindow = function () {
      var value = Number(start.value);
      windowOutput.value = value + '–' + (value + 16) + ' s';
      region.setAttribute('x', String(value * 10));
      description.textContent = 'Synthetic trace: selected read window from ' + value + ' to ' + (value + 16) + ' seconds in a sixty-second strip.';
    };
    start.addEventListener('input', updateWindow);
    windowDemo.querySelector('[data-reset]').addEventListener('click', function () {
      start.value = '8';
      updateWindow();
    });
    updateWindow();
  }

  /* Seam demo: a real zero-phase high-pass filter run on a synthetic signal,
     once over the whole signal and once per window with optional context. */
  var seamDemo = document.querySelector('[data-demo="seam"]');
  if (seamDemo) {
    var FS = 100, SECONDS = 8, N = FS * SECONDS, HALF = N / 2;
    var signal = [];
    for (var i = 0; i < N; i += 1) {
      var t = i / FS;
      // Slow drift plus faster rhythms; deterministic, no noise source.
      signal.push(3 * Math.sin(2 * Math.PI * 0.15 * t + 0.4) + 1.2 * Math.sin(2 * Math.PI * 6 * t) +
        0.9 * Math.sin(2 * Math.PI * 4 * t + 2));
    }
    // Second-order Butterworth high-pass at 1 Hz (RBJ biquad coefficients).
    var w0 = 2 * Math.PI * 1 / FS, alpha = Math.sin(w0) / (2 * Math.SQRT1_2), cos = Math.cos(w0);
    var a0 = 1 + alpha;
    var b = [(1 + cos) / 2 / a0, -(1 + cos) / a0, (1 + cos) / 2 / a0];
    var a = [-2 * cos / a0, (1 - alpha) / a0];
    var pass = function (x) {
      var y = new Array(x.length), x1 = 0, x2 = 0, y1 = 0, y2 = 0;
      for (var k = 0; k < x.length; k += 1) {
        y[k] = b[0] * x[k] + b[1] * x1 + b[2] * x2 - a[0] * y1 - a[1] * y2;
        x2 = x1; x1 = x[k]; y2 = y1; y1 = y[k];
      }
      return y;
    };
    var zeroPhase = function (x) { return pass(pass(x).reverse()).reverse(); };
    var full = zeroPhase(signal);
    var range = Math.max.apply(null, full) - Math.min.apply(null, full);
    var windowed = function (contextSeconds) {
      var pad = Math.round(contextSeconds * FS), out = [];
      [[0, HALF], [HALF, N]].forEach(function (span) {
        var from = Math.max(0, span[0] - pad), to = Math.min(N, span[1] + pad);
        var filtered = zeroPhase(signal.slice(from, to));
        out = out.concat(filtered.slice(span[0] - from, span[0] - from + (span[1] - span[0])));
      });
      return out;
    };
    var scale = 50 / (Math.max.apply(null, full.map(Math.abs)) || 1);
    var points = function (values, mid, factor) {
      return values.map(function (v, k) {
        return (k * 600 / (N - 1)).toFixed(1) + ',' + (mid - v * factor).toFixed(1);
      }).join(' ');
    };
    var slider = seamDemo.querySelector('input');
    var updateSeam = function () {
      var context = Number(slider.value);
      var joined = windowed(context);
      var diff = joined.map(function (v, k) { return v - full[k]; });
      var nearJoin = diff.slice(HALF - FS, HALF + FS).map(Math.abs);
      var worst = Math.max.apply(null, nearJoin) / range * 100;
      seamDemo.querySelector('[data-seam-full]').setAttribute('points', points(full, 70, scale));
      seamDemo.querySelector('[data-seam-windowed]').setAttribute('points', points(joined, 70, scale));
      seamDemo.querySelector('[data-seam-error]').setAttribute('points', points(diff.map(function (v) {
        return Math.max(-24, Math.min(24, v * scale));
      }), 175, 1));
      // Each window reads past the join into its neighbour: shade both reaches.
      var width = context * FS * 600 / N;
      var shade = seamDemo.querySelector('[data-seam-context]');
      shade.setAttribute('x', (300 - width).toFixed(1));
      shade.setAttribute('width', (2 * width).toFixed(1));
      seamDemo.querySelector('output[for="seam-context"]').value = context + ' s';
      var shown = worst < 0.01 ? '< 0.01%' : worst.toFixed(worst < 1 ? 2 : 1) + '%';
      seamDemo.querySelector('[data-seam-readout]').value = shown;
      seamDemo.querySelector('[data-seam-desc]').textContent = 'With ' + context +
        ' seconds of context per side, the joined windows differ from the whole-signal result by at most ' +
        shown + ' of the signal range near the join.';
    };
    slider.addEventListener('input', updateSeam);
    updateSeam();
  }

  var ablation = document.querySelector('[data-demo="leakage"]');
  if (ablation) {
    ablation.addEventListener('change', function () {
      var leaked = ablation.querySelector('input[value="leaked"]').checked;
      ablation.querySelector('output').value = leaked ? '0.925' : '~0.15';
      ablation.querySelector('[data-ablation-bar]').setAttribute('width', leaked ? '555' : '90');
      ablation.querySelector('svg').setAttribute('aria-label', 'Recorded R squared comparison, ' + (leaked ? '0.925 with the unavailable feature' : 'approximately 0.15 using quote-time inputs'));
      ablation.querySelector('.ablation-readout > span').textContent = leaked ? 'Reported comparison with the unavailable feature · R²' : 'Quote-time comparison · R²';
      ablation.querySelector('[data-ablation-explanation]').textContent = leaked
        ? 'The reported R² of 0.925 used realised annual medical cost: a field that does not exist when a new applicant receives a quote. The stronger score does not make that input usable.'
        : 'Realised annual cost is not available for a new applicant at quote time. The fixed-model ablation put the quote-time result near R² 0.15.';
    });
  }

  var dialog = document.querySelector('.figure-dialog');
  if (dialog && typeof dialog.showModal === 'function') {
    document.querySelectorAll('[data-expand-figure]').forEach(function (button) {
      button.addEventListener('click', function () {
        var figure = button.previousElementSibling;
        if (!figure || !figure.matches('figure')) return;
        var copy = figure.cloneNode(true);
        // A cloned diagram must not duplicate IDs or accessible-name references.
        copy.querySelectorAll('[id]').forEach(function (element) {
          var oldId = element.id;
          var newId = 'expanded-' + oldId;
          copy.querySelectorAll('[aria-labelledby]').forEach(function (labelled) {
            labelled.setAttribute('aria-labelledby', labelled.getAttribute('aria-labelledby').split(' ').map(function (id) { return id === oldId ? newId : id; }).join(' '));
          });
          element.id = newId;
        });
        dialog.querySelector('[data-figure-content]').replaceChildren(copy);
      });
    });
  }

  // All three dialogs share the same opening, dismissal and focus behaviour.
  document.querySelectorAll('dialog').forEach(function (modal) {
    var openers = document.querySelectorAll('[data-open-dialog="' + modal.id + '"]');
    if (typeof modal.showModal !== 'function') {
      openers.forEach(function (button) { button.hidden = true; });
      return;
    }
    var returnTo;
    openers.forEach(function (button) {
      button.addEventListener('click', function () {
        if (document.querySelector('dialog[open]')) return;
        returnTo = document.activeElement;
        modal.showModal();
        document.body.classList.add('has-modal');
      });
    });
    modal.querySelectorAll('[data-dialog-close]').forEach(function (button) {
      button.addEventListener('click', function () { modal.close(); });
    });
    modal.addEventListener('click', function (event) {
      if (event.target !== modal) return;
      var rect = modal.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right ||
          event.clientY < rect.top || event.clientY > rect.bottom) modal.close();
    });
    modal.addEventListener('close', function () {
      if (document.querySelector('dialog[open]')) return;
      document.body.classList.remove('has-modal');
      if (returnTo && returnTo.isConnected) returnTo.focus();
    });
  });

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Scrolling can bring an entry under a stationary pointer. Wait for movement.
  document.querySelectorAll('.work-entry .sketch').forEach(function (sketch) {
    var entry = sketch.closest('.work-entry');
    entry.addEventListener('pointermove', function (event) {
      if (event.pointerType !== 'touch' && event.buttons === 0) {
        entry.classList.add('is-sketch-hovered');
      }
    });
    entry.addEventListener('pointerleave', function () {
      entry.classList.remove('is-sketch-hovered');
    });
  });

  /* Headline figures count to their value once, when first seen. The HTML
     already holds the final text, which is restored exactly at the end; the
     width is reserved first so nothing around the number moves. */
  var counters = document.querySelectorAll('[data-count-from]');
  if (counters.length && !reduceMotion && 'IntersectionObserver' in window) {
    var runCounter = function (element) {
      var finalText = element.textContent;
      var from = parseFloat(element.getAttribute('data-count-from'));
      var to = parseFloat(finalText);
      var decimals = Math.max((finalText.split('.')[1] || '').length,
        (element.getAttribute('data-count-from').split('.')[1] || '').length);
      if (isNaN(from) || isNaN(to)) return;
      element.style.display = 'inline-block';
      element.style.textAlign = 'right';
      element.textContent = from.toFixed(decimals);
      var startWidth = element.getBoundingClientRect().width;
      element.textContent = finalText;
      element.style.minWidth = Math.ceil(Math.max(startWidth, element.getBoundingClientRect().width)) + 'px';
      var started = null;
      var frame = function (time) {
        if (started === null) started = time;
        var t = Math.min(1, (time - started) / 1100);
        var eased = 1 - Math.pow(1 - t, 3);
        element.textContent = t < 1 ? (from + (to - from) * eased).toFixed(decimals) : finalText;
        if (t < 1) requestAnimationFrame(frame);
      };
      element.textContent = from.toFixed(decimals);
      requestAnimationFrame(frame);
    };
    var counterObserver = new IntersectionObserver(function (changes) {
      changes.forEach(function (change) {
        if (!change.isIntersecting) return;
        counterObserver.unobserve(change.target);
        runCounter(change.target);
      });
    }, { threshold: 0.8 });
    counters.forEach(function (counter) { counterObserver.observe(counter); });
  }

  var contents = document.querySelector('.case-contents');
  if (contents && 'IntersectionObserver' in window) {
    var contentsLinks = Array.from(contents.querySelectorAll('a[href^="#"]'));
    var observed = {};
    var observer = new IntersectionObserver(function (changes) {
      changes.forEach(function (change) { observed[change.target.id] = change.isIntersecting; });
      var current = contentsLinks.find(function (link) { return observed[link.hash.slice(1)]; });
      if (!current) return;
      contentsLinks.forEach(function (link) {
        if (link === current) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
      });
    }, { rootMargin: '-90px 0px -45% 0px' });
    contentsLinks.forEach(function (link) {
      var target = document.getElementById(link.hash.slice(1));
      if (target) observer.observe(target);
    });
  }
})();
