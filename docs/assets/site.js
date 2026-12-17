// Shows "Open now" / "Closed now" using shop hours in India time (Asia/Kolkata).
(function () {
  var el = document.querySelector('[data-status]');
  if (!el || !window.Intl) return;
  try {
    var H = JSON.parse(el.getAttribute('data-hours'));
    var lang = document.documentElement.lang || 'en';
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
  } catch (e) { /* status is optional */ }
})();
