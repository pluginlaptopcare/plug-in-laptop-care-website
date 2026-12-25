// Plug In Laptop Care — small enhancements. The site works without this file.
(function () {
  var doc = document.documentElement;
  doc.classList.add('js');
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Header turns solid after scrolling
  var onScroll = function () {
    var top = document.querySelector('.top');
    if (top) top.classList.toggle('solid', window.scrollY > 24);
    spy();
  };
  // Highlight the menu item for the section on screen (or the current page)
  var spy = function () {
    var line = window.innerHeight * 0.4, on = null, page = null;
    document.querySelectorAll('.menu a').forEach(function (a) {
      if (a.hasAttribute('aria-current')) page = a;
      var h = a.getAttribute('href') || '';
      var sec = h.charAt(0) === '#' && h.length > 1 && document.getElementById(h.slice(1));
      if (!sec) return;
      var r = sec.getBoundingClientRect();
      if (r.top <= line && r.bottom > line) on = a;
    });
    on = on || page;
    document.querySelectorAll('.menu a').forEach(function (a) { a.classList.toggle('on', a === on); });
  };
  window.addEventListener('scroll', onScroll, { passive: true });

  // Mobile menu (delegated, so it keeps working after a page swap)
  document.addEventListener('click', function (ev) {
    var top = document.querySelector('.top'), mb = document.querySelector('.mbtn');
    if (!top || !mb) return;
    if (ev.target.closest('.mbtn')) {
      var open = top.classList.toggle('open');
      mb.setAttribute('aria-expanded', open ? 'true' : 'false');
    } else if (ev.target.closest('.menu a')) {
      top.classList.remove('open'); mb.setAttribute('aria-expanded', 'false');
    }
  });

  // ---------- iOS-style page changes in the same window ----------
  // Internal links are loaded in the background and swapped in with a slide,
  // instead of a full page reload. Anything unusual falls back to a normal link.
  var cache = {};
  var pageKey = function (u) { return u.pathname + u.search; };
  var shown = pageKey(location);   // the page that is on screen now
  var strip = function (u) { return u.split('#')[0]; };
  var internal = function (a) {
    if (!a || a.hasAttribute('download') || (a.target && a.target !== '_self')) return null;
    var url;
    // Links belong to the page on screen; during Back the address bar is already one step ahead
    try { url = new URL(a.getAttribute('href'), location.origin + shown); } catch (x) { return null; }
    if (url.origin !== location.origin || !/(\/|\.html)$/.test(url.pathname)) return null;
    if (pageKey(url) === shown && pageKey(location) === shown) return null; // same page / #hash
    return url;
  };
  var fetchPage = function (u) {
    u = strip(u);
    if (!cache[u]) {
      cache[u] = fetch(u, { credentials: 'same-origin' }).then(function (r) {
        if (!r.ok || (r.headers.get('content-type') || '').indexOf('html') < 0) throw new Error('not html');
        return r.text();
      });
      cache[u].catch(function () { delete cache[u]; });
    }
    return cache[u];
  };
  var canRoute = !!(window.fetch && window.DOMParser && history.pushState && location.protocol !== 'file:');
  var idx = (history.state && history.state.plc) || 1;
  var busy = false, saveTimer = null;
  var saveScroll = function () {
    clearTimeout(saveTimer);
    try { history.replaceState({ plc: idx, y: window.scrollY }, ''); } catch (x) {}
  };
  if (canRoute) {
    try {
      history.scrollRestoration = 'manual';
      var st = history.state;
      if (st && typeof st.y === 'number' && st.y > 0) window.scrollTo({ top: st.y, left: 0, behavior: 'instant' });
      else if (st && location.hash.length > 1) {
        var hashEl = document.getElementById(decodeURIComponent(location.hash.slice(1)));
        if (hashEl) hashEl.scrollIntoView({ behavior: 'instant' });
      }
      history.replaceState({ plc: idx, y: window.scrollY }, '');
      window.addEventListener('scroll', function () {
        clearTimeout(saveTimer);
        saveTimer = setTimeout(function () { if (!busy) saveScroll(); }, 200);
      }, { passive: true });
    } catch (x) { canRoute = false; }
  }

  // Gujarati / Hindi fonts are loaded before the page is shown, so the text does not jump
  var addSheets = function (nd, base) {
    var have = {}, waits = [];
    document.querySelectorAll('link[rel="stylesheet"]').forEach(function (l) { have[l.href] = 1; });
    nd.querySelectorAll('link[rel="stylesheet"]').forEach(function (l) {
      var h = new URL(l.getAttribute('href'), base).href;
      if (have[h]) return;
      var n = document.createElement('link'); n.rel = 'stylesheet'; n.href = h;
      waits.push(new Promise(function (ok) { n.onload = n.onerror = ok; }));
      document.head.appendChild(n);
    });
    return Promise.all(waits);
  };
  var FONT = { gu: ['Noto Sans Gujarati', '\u0a97'], hi: ['Noto Sans Devanagari', '\u0939'] };
  var ready = function (nd, base) {
    var f = FONT[nd.documentElement.lang];
    var work = addSheets(nd, base).then(function () {
      if (!f || !document.fonts || !document.fonts.load) return;
      return Promise.all(['400', '600', '800'].map(function (w) { return document.fonts.load(w + ' 16px "' + f[0] + '"', f[1]); }));
    }).catch(function () {});
    return Promise.race([work, new Promise(function (ok) { setTimeout(ok, 700); })]);
  };

  var apply = function (nd) {
    document.title = nd.title;
    doc.lang = nd.documentElement.lang || doc.lang;
    doc.classList.remove('intro', 'no-vt');
    var md = document.querySelector('meta[name="description"]'), nmd = nd.querySelector('meta[name="description"]');
    if (md && nmd) md.setAttribute('content', nmd.getAttribute('content'));
    // Keep the logo that is already on screen, so it does not blink
    var logos = document.querySelectorAll('.logo-img');
    document.body.className = nd.body.className;
    document.body.innerHTML = nd.body.innerHTML;
    document.querySelectorAll('.logo-img').forEach(function (n, i) { if (logos[i]) n.replaceWith(logos[i]); });
  };
  // Show everything on or above the screen at once; only blocks further down animate in
  var settle = function () {
    var els = [];
    document.querySelectorAll('.rv,[data-count],.steps').forEach(function (el) {
      if (el.getBoundingClientRect().top < window.innerHeight) els.push(el);
    });
    els.forEach(function (el) { el.classList.add('in', 'now'); });
    setTimeout(function () { els.forEach(function (el) { el.classList.remove('now'); }); }, 400);
  };

  var running = null, turn = 0, pending = null;
  var go = function (url, type, pop, still) {
    var target = url.href;
    if (!pop && pending === target) return;   // double tap
    pending = target;
    busy = true;
    clearTimeout(saveTimer);
    var mine = ++turn;
    fetchPage(target).then(function (html) {
      var nd = new DOMParser().parseFromString(html, 'text/html');
      return ready(nd, target).then(function () { return nd; });
    }).then(function (nd) {
      if (mine !== turn) return;              // a newer tap took over
      var swap = function () {
        if (!pop) {
          saveScroll();
          idx += 1;
          history.pushState({ plc: idx, y: 0 }, '', target);
        }
        shown = pageKey(url);
        apply(nd);
        var y = 0;
        if (pop && history.state && typeof history.state.y === 'number') y = history.state.y;
        else if (url.hash) {
          var el = document.getElementById(decodeURIComponent(url.hash.slice(1)));
          if (el) y = el.getBoundingClientRect().top + window.scrollY - 80;
        }
        window.scrollTo({ top: y, left: 0, behavior: 'instant' });
        settle();
        init();
        onScroll();
        pending = null;
        busy = false;
      };
      if (running) { try { running.skipTransition(); } catch (x) {} }
      ['vt', 'vt-push', 'vt-back', 'vt-fade'].forEach(function (c) { doc.classList.remove(c); });
      if (document.startViewTransition && !reduce && !still) {
        doc.classList.add('vt', 'vt-' + type);
        var t = document.startViewTransition(swap);
        running = t;
        t.ready.catch(function () {});
        t.finished.catch(function () {}).then(function () { if (running === t) { running = null; doc.classList.remove('vt', 'vt-' + type); } });
      } else {
        swap();
        if (!reduce && !still) {
          document.body.classList.add('enter-' + type);
          setTimeout(function () { document.body.classList.remove('enter-' + type); }, 600);
        }
      }
    }).catch(function () {
      if (mine !== turn) return;
      // Network or hosting problem: do a normal page load instead
      try { sessionStorage.setItem('plc-vt', type); } catch (x) {}
      location.href = target;
    });
  };

  document.addEventListener('click', function (ev) {
    if (ev.defaultPrevented || ev.button !== 0 || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.altKey) return;
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (canRoute && !busy && a && a.hash && a.origin === location.origin && pageKey(a) === shown) saveScroll();
    if (canRoute && a && !a.hash && (!a.target || a.target === '_self') && a.origin === location.origin &&
        pageKey(a) === shown && pageKey(location) === shown) {
      // Already on this page (logo, current language): glide to the top instead of reloading
      ev.preventDefault();
      turn += 1; pending = null; busy = false;
      window.scrollTo({ top: 0, left: 0, behavior: reduce ? 'instant' : 'smooth' });
      return;
    }
    var url = internal(a);
    if (!url) return;
    var type = a.getAttribute('data-vt') || 'push';
    if (!canRoute) { try { sessionStorage.setItem('plc-vt', type); } catch (x) {} return; }
    ev.preventDefault();
    go(url, type, false);
  });

  window.addEventListener('popstate', function (ev) {
    if (!canRoute) return;
    clearTimeout(saveTimer);
    var st = ev.state;
    if (pageKey(location) === shown) {
      // Same page: a menu link to a section, or Back / Forward between sections
      turn += 1; pending = null; busy = false;
      if (st && st.plc) {
        idx = st.plc;
        window.scrollTo({ top: st.y || 0, left: 0, behavior: 'instant' });
        settle();
      } else {
        idx += 1;
        history.replaceState({ plc: idx, y: window.scrollY }, '');
      }
      return;
    }
    var type = st && st.plc && st.plc > idx ? 'push' : 'back';
    if (st && st.plc) idx = st.plc;
    // iPhone's swipe-back already moves the page, so do not slide it a second time
    go(new URL(location.href), type, true, ev.hasUAVisualTransition === true);
  });

  // Load pages in the background before they are tapped, so the slide starts instantly
  var warm = function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href]');
    var url = canRoute && internal(a);
    if (url) fetchPage(url.href).catch(function () {});
  };
  document.addEventListener('pointerover', warm, { passive: true });
  document.addEventListener('touchstart', warm, { passive: true });
  document.addEventListener('focusin', warm);
  var idle = window.requestIdleCallback || function (f) { setTimeout(f, 1500); };
  window.addEventListener('load', function () {
    if (!canRoute) return;
    idle(function () {
      document.querySelectorAll('.top a[href]').forEach(function (a) {
        var url = internal(a);
        if (url) fetchPage(url.href).catch(function () {});
      });
    });
  });

  function init() {
  var lang = doc.lang || 'en';
  // Reveal on scroll + counters + steps line
  var count = function (el) {
    var end = parseFloat(el.getAttribute('data-count'));
    var dec = (el.getAttribute('data-count').split('.')[1] || '').length;
    var suf = el.getAttribute('data-suf') || '';
    if (reduce) { el.textContent = end.toFixed(dec) + suf; return; }
    var t0 = null, dur = 1400;
    var step = function (t) {
      if (!t0) t0 = t;
      var p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = (end * e).toFixed(dec) + suf;
      if (p < 1) requestAnimationFrame(step);
      else el.textContent = el.getAttribute('data-count') + suf;
    };
    requestAnimationFrame(step);
  };
  var items = document.querySelectorAll('.rv,[data-count],.steps');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        var done = el.classList.contains('in');
        el.classList.add('in');
        if (el.hasAttribute('data-count') && !done) count(el);
        io.unobserve(el);
      });
    }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Spotlight that follows the pointer on service tiles
  document.querySelectorAll('.tile').forEach(function (t) {
    t.addEventListener('pointermove', function (ev) {
      var r = t.getBoundingClientRect();
      t.style.setProperty('--mx', (ev.clientX - r.left) + 'px');
      t.style.setProperty('--my', (ev.clientY - r.top) + 'px');
    });
  });

  // Problem picker -> service + WhatsApp message
  var picker = document.getElementById('picker');
  if (picker) {
    var data = JSON.parse(document.getElementById('picker-data').textContent);
    var box = document.getElementById('answer');
    picker.querySelectorAll('button').forEach(function (b) {
      b.addEventListener('click', function () {
        picker.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
        b.setAttribute('aria-pressed', 'true');
        var svc = data.services[b.getAttribute('data-svc')];
        var msg = data.msg.replace('{p}', b.textContent.trim());
        box.classList.remove('empty', 'swap');
        void box.offsetWidth;
        box.classList.add('swap');
        box.innerHTML = '';
        var ib = document.createElement('span'); ib.className = 'ib';
        ib.innerHTML = document.getElementById('icon-' + b.getAttribute('data-svc')).innerHTML;
        var h = document.createElement('h3'); h.textContent = svc.t;
        var p = document.createElement('p'); p.textContent = svc.d;
        var a = document.createElement('a'); a.className = 'btn wa';
        a.href = 'https://wa.me/' + data.wa + '?text=' + encodeURIComponent(msg);
        a.rel = 'noopener';
        a.innerHTML = document.getElementById('icon-whatsapp').innerHTML;
        a.appendChild(document.createTextNode(data.send));
        box.appendChild(ib); box.appendChild(h); box.appendChild(p); box.appendChild(a);
      });
    });
  }

  // Live Google reviews (only when an API key and Place ID are set in content/business.json)
  var live = document.getElementById('live-reviews');
  if (live) {
    var esc = function (x) { var d = document.createElement('div'); d.textContent = x == null ? '' : String(x); return d.innerHTML; };
    var render = function (place) {
      var n = place.userRatingCount, r = place.rating;
      if (typeof r === 'number') {
        document.querySelectorAll('[data-live="rating"]').forEach(function (el) {
          el.setAttribute('data-count', r.toFixed(1));
          el.textContent = r.toFixed(1) + (el.classList.contains('num') ? '★' : '');
        });
      }
      if (typeof n === 'number') {
        var label = live.getAttribute('data-count-tpl').replace('{n}', n.toLocaleString(lang + '-IN'));
        document.querySelectorAll('[data-live="sub"]').forEach(function (el) { el.textContent = label; });
        document.querySelectorAll('[data-live="count"]').forEach(function (el) {
          el.setAttribute('data-count', n); el.setAttribute('data-suf', ''); el.textContent = n + '';
        });
      }
      var list = document.getElementById('rlist');
      var html = '';
      (place.reviews || []).forEach(function (rv) {
        var a = rv.authorAttribution || {};
        var stars = '★★★★★'.slice(0, Math.round(rv.rating || 0)) + '☆☆☆☆☆'.slice(0, 5 - Math.round(rv.rating || 0));
        var text = rv.text || rv.originalText || '';
        var pic = a.photoURI ? '<img src="' + esc(a.photoURI) + '" alt="" loading="lazy" referrerpolicy="no-referrer">' : '<span class="ph">' + esc((a.displayName || '?').charAt(0)) + '</span>';
        var who = '<span>' + pic + '</span><span><strong>' + esc(a.displayName || '') + '</strong><span>' + esc(rv.relativePublishTimeDescription || '') + '</span></span>';
        html += '<article class="rv-item">' +
          (a.uri ? '<a class="rv-who" href="' + esc(a.uri) + '" rel="noopener">' + who + '</a>' : '<div class="rv-who">' + who + '</div>') +
          '<div class="stars" aria-label="' + esc(rv.rating) + '/5">' + stars + '</div>' +
          (text ? '<p>' + esc(text) + '</p>' : '') + '</article>';
      });
      if (html) { list.innerHTML = html; live.hidden = false; }
    };
    window.plcMapsReady = function () {
      google.maps.importLibrary('places').then(function (lib) {
        var place = new lib.Place({ id: live.getAttribute('data-place'), requestedLanguage: lang });
        return place.fetchFields({ fields: ['rating', 'userRatingCount', 'reviews'] }).then(function () { render(place); });
      }).catch(function () { /* keep the built-in summary */ });
    };
    var loadMaps = function () {
      if (window.google && window.google.maps && window.google.maps.importLibrary) { window.plcMapsReady(); return; }
      var sc = document.createElement('script');
      sc.async = true;
      sc.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(live.getAttribute('data-key')) +
        '&v=weekly&loading=async&language=' + lang + '&callback=plcMapsReady';
      document.head.appendChild(sc);
    };
    // Load Google only when the reviews come near the screen (faster page, fewer API calls)
    if ('IntersectionObserver' in window) {
      var lo = new IntersectionObserver(function (en) {
        if (en.some(function (x) { return x.isIntersecting; })) { lo.disconnect(); loadMaps(); }
      }, { rootMargin: '600px 0px' });
      lo.observe(document.getElementById('reviews') || live);
    } else { loadMaps(); }
  }

  // Open now / closed now, in India time
  var el = document.querySelector('[data-status]');
  if (el && window.Intl) {
    try {
      var H = JSON.parse(el.getAttribute('data-hours'));
      var parts = new Intl.DateTimeFormat('en-GB', {
        timeZone: 'Asia/Kolkata', weekday: 'short', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
      }).formatToParts(new Date());
      var get = function (t) { for (var i = 0; i < parts.length; i++) if (parts[i].type === t) return parts[i].value; };
      var days = ['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa'];
      var wk = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 }[get('weekday')];
      var now = Number(get('hour')) * 60 + Number(get('minute'));
      var mins = function (s) { var a = s.split(':'); return Number(a[0]) * 60 + Number(a[1]); };
      var fmt = function (s) {
        var a = s.split(':');
        var d = new Date(Date.UTC(2000, 0, 1, Number(a[0]), Number(a[1])));
        return new Intl.DateTimeFormat(lang + '-IN', { hour: 'numeric', minute: '2-digit', timeZone: 'UTC' }).format(d);
      };
      var today = H[days[wk]] || [];
      var text = '';
      for (var i = 0; i < today.length; i++) {
        if (now >= mins(today[i][0]) && now < mins(today[i][1])) {
          text = el.getAttribute('data-open').replace('{t}', fmt(today[i][1]));
          el.classList.add('is-open');
          break;
        }
      }
      if (!text) {
        var next = null;
        for (var j = 0; j < today.length && !next; j++) if (mins(today[j][0]) > now) next = today[j];
        for (var k = 1; k < 8 && !next; k++) { var d = H[days[(wk + k) % 7]]; if (d && d.length) next = d[0]; }
        if (next) text = el.getAttribute('data-closed').replace('{t}', fmt(next[0]));
      }
      if (text) { el.textContent = text; el.hidden = false; }
      var row = document.querySelector('.hours tr[data-days~="' + days[wk] + '"]');
      if (row) row.classList.add('today');
    } catch (e) { /* optional */ }
  }
  }
  init();
  onScroll();
})();
