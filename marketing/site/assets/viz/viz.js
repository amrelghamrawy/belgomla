/* Data boards (viz.css): the motion and the read-outs.
   - Each [data-viz] plays once when it comes into view (any part of it above the screen's lowest eighth): html.viz-on holds the start state
     (viz.css), .is-in lets the transitions run, numbers marked [data-count] count up to the figure the
     HTML already prints. An accounts panel that a tab shows plays again.
   - The line chart [data-lc] snaps a crosshair to the nearest day under the pointer or the arrow keys
     and reads both periods in one tooltip; the same figures are in the table beside it.
   - [data-dist] switches its ranked bars between two breakdowns.
   Without this file every chart is drawn in its final state; under prefers-reduced-motion nothing moves. */

import ui from '../ui/ui.js';

const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement;
const fmt = (v, dec) => v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
const ease = t => 1 - Math.pow(1 - t, 3);

/* ---------------------------------------------------------------- numbers */
function countsIn(el) { return [...el.querySelectorAll('[data-count]')]; }
function resetCount(n) {
  const dec = +(n.dataset.dec ?? 2);
  n.textContent = fmt(+(n.dataset.from ?? 0), dec);
}
function runCount(n) {
  const to = +n.dataset.count, from = +(n.dataset.from ?? 0), dec = +(n.dataset.dec ?? 2);
  const dur = +(n.dataset.dur ?? 1400), delay = +(n.dataset.delay ?? 250);
  cancelAnimationFrame(n.__raf);
  clearTimeout(n.__t);
  n.__t = setTimeout(() => {
    const t0 = performance.now();
    const step = now => {
      const k = Math.min(1, (now - t0) / dur);
      n.textContent = fmt(from + (to - from) * ease(k), dec);
      if (k < 1) n.__raf = requestAnimationFrame(step);
    };
    n.__raf = requestAnimationFrame(step);
  }, delay);
}

/* ---------------------------------------------------------------- play / replay */
function play(el) {
  el.classList.add('is-in');
  countsIn(el).forEach(runCount);
}
// back to the start state at once: with the transitions on, the marks would first run backwards
function rewind(el) {
  el.classList.add('is-reset');
  el.classList.remove('is-in');
  countsIn(el).forEach(resetCount);
  void el.offsetWidth;
  el.classList.remove('is-reset');
}

function boards() {
  const all = [...document.querySelectorAll('[data-viz]')];
  if (reduced) { all.forEach(el => el.classList.add('is-in')); return; }
  root.classList.add('viz-on');
  all.forEach(rewind);
  if (!('IntersectionObserver' in window)) { all.forEach(play); return; }
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    io.unobserve(e.target);
    e.target.__seen = true;
    play(e.target);
  }), { rootMargin: '0px 0px -12% 0px' });   // as soon as any of it is above the screen's lowest eighth: a board taller than the screen (a phone) never waits half-shown
  all.forEach(el => io.observe(el));

  // a panel shown by its tab plays again (system.js toggles [hidden])
  const mo = new MutationObserver(ms => ms.forEach(m => {
    const el = m.target;
    if (el.hidden) return;
    rewind(el);
    requestAnimationFrame(() => play(el));
  }));
  all.filter(el => el.hasAttribute('hidden') || el.closest('[role="tabpanel"], .viz-panel'))
     .forEach(el => mo.observe(el, { attributes: true, attributeFilter: ['hidden'] }));
}

/* ---------------------------------------------------------------- line chart read-out */
function lineChart(lc) {
  const src = lc.querySelector('script[type="application/json"]');
  if (!src) return;
  const data = JSON.parse(src.textContent);
  const plot = lc.querySelector('.lc__plot');
  const n = data.c.length, max = +(lc.dataset.max || 75000);
  const xAt = i => 100 - i * (100 / (n - 1));            // oldest on the right, as the dashboard draws it
  const yAt = v => 100 - (v / max) * 100;

  const make = (cls, tag = 'span') => { const e = document.createElement(tag); e.className = cls; e.hidden = true; plot.append(e); return e; };
  const cross = make('lc__cross'), dCur = make('lc__hdot lc__hdot--cur'), dPrev = make('lc__hdot lc__hdot--prev');
  const tip = make('lc__tip', 'div');
  tip.setAttribute('aria-hidden', 'true');
  const head = document.createElement('b');
  const row = (keyCls) => {
    const p = document.createElement('p'), k = document.createElement('i'), s = document.createElement('strong'), l = document.createElement('span');
    k.className = 'k ' + keyCls; p.append(k, s, l); tip.append(p); return { s, l };
  };
  head.textContent = lc.dataset.unit || 'صافي المبيعات · ج.م';
  tip.append(head);
  const rCur = row('k--cur'), rPrev = row('k--prev');
  const hit = document.createElement('div');
  hit.className = 'lc__hit';
  plot.append(hit);

  let idx = n - 1;
  const show = i => {
    idx = Math.max(0, Math.min(n - 1, i));
    const x = xAt(idx) + '%';
    [cross, dCur, dPrev, tip].forEach(e => { e.hidden = false; e.style.setProperty('--x', x); });
    dCur.style.setProperty('--y', yAt(data.c[idx]) + '%');
    dPrev.style.setProperty('--y', yAt(data.p[idx]) + '%');
    rCur.s.textContent = fmt(data.c[idx], 2); rCur.l.textContent = data.d[idx];
    rPrev.s.textContent = fmt(data.p[idx], 2); rPrev.l.textContent = data.pd[idx];
    tip.classList.toggle('is-flip', xAt(idx) > 58);
    lc.classList.add('is-reading');
  };
  const hide = () => { [cross, dCur, dPrev, tip].forEach(e => { e.hidden = true; }); lc.classList.remove('is-reading'); };
  const fromPointer = e => {
    const r = plot.getBoundingClientRect();
    const fx = (e.clientX - r.left) / r.width;
    show(Math.round((1 - fx) * (n - 1)));
  };
  hit.addEventListener('pointermove', fromPointer);
  hit.addEventListener('pointerdown', fromPointer);
  hit.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') hide(); });
  lc.addEventListener('focus', () => show(idx));
  lc.addEventListener('blur', hide);
  lc.addEventListener('keydown', e => {
    // on screen the newer day is to the left
    const d = { ArrowLeft: 1, ArrowRight: -1, Home: -n, End: n }[e.key];
    if (d === undefined) return;
    e.preventDefault();
    show(idx + d);
  });
}

/* ---------------------------------------------------------------- the breakdown switch */
function dist(card) {
  const btns = [...card.querySelectorAll('[data-set-btn]')];
  const lists = [...card.querySelectorAll('.rb[data-set]')];
  btns.forEach(b => b.addEventListener('click', () => {
    const want = b.dataset.setBtn;
    btns.forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    lists.forEach(l => {
      const on = l.dataset.set === want;
      if (on === !l.hidden) return;
      l.hidden = !on;
      if (on && !reduced) {
        l.classList.add('is-swap');
        void l.offsetWidth;
        requestAnimationFrame(() => l.classList.remove('is-swap'));
      }
    });
  }));
}

/* ---------------------------------------------------------------- the confirmation loop (the hero, the orders board)
   One cycle (4 s): order 1042 turns «اتأكد» (is-confirm; in the hero the WhatsApp message to the customer comes
   up with is-sent), then both go back
   to the finished picture. ui.loop runs it only on screen, gives it the kit's pause button and holds it under
   reduced motion; like the kit's collage it does not run on a phone. The cards drift while it runs. */
function confirmLoop(box) {
  if (reduced || innerWidth < 640) return;
  const still = () => box.classList.remove('is-confirm', 'is-sent');
  box.classList.add('is-live');
  ui.loop(box, async api => {
    await api.wait(500);
    box.classList.add('is-confirm');
    await api.wait(800);
    box.classList.add('is-sent');
    await api.wait(2000);
    box.classList.remove('is-sent');
    await api.wait(400);
    box.classList.remove('is-confirm');
    await api.wait(300);
  }, { still, rest: 2600 });
}

/* ---------------------------------------------------------------- tabs that turn by themselves
   [role=tablist][data-rotate="3000"]: the open tab's .tab-timer fills over that many ms (viz.css) and its
   animationend opens the next tab through system.js (a plain click(), so its panels and the boards' replay
   follow). The timer is CSS, so holding it is animation-play-state: off screen, a hidden page, or keyboard
   focus in the tablist. A tab the visitor picks, or [data-rotate-toggle], stops it; the toggle starts it again. */
function rotate(list) {
  const tabs = [...list.querySelectorAll('[role="tab"]')];
  if (reduced || tabs.length < 2) return;
  const btn = document.querySelector(`[data-rotate-toggle="${list.id}"]`);
  const board = document.getElementById((tabs[0].getAttribute('aria-controls') || '').split(/\s+/).pop())?.closest('.viz-board') || list;
  let stopped = false, seen = false, focus = false;
  tabs.forEach(t => {
    const timer = document.createElement('span');
    timer.className = 'tab-timer';
    timer.setAttribute('aria-hidden', 'true');
    timer.append(document.createElement('i'));
    t.append(timer);
  });
  list.style.setProperty('--rotate', `${+list.dataset.rotate || 3000}ms`);
  const sync = () => list.classList.toggle('is-held', stopped || focus || !seen || document.hidden);
  const set = run => {
    stopped = !run;
    list.classList.toggle('is-rotating', run);
    if (btn) {
      btn.classList.toggle('is-off', !run);
      btn.setAttribute('aria-label', run ? btn.dataset.labelOn : btn.dataset.labelOff);
    }
    sync();
  };
  list.addEventListener('animationend', e => {
    if (stopped || !e.target.closest('.tab-timer')) return;
    const i = tabs.findIndex(t => t.getAttribute('aria-selected') === 'true');
    tabs[(i + 1) % tabs.length].click();
  });
  tabs.forEach(t => {
    t.addEventListener('click', e => { if (e.isTrusted) set(false); });
    t.addEventListener('keydown', e => { if (/^Arrow|^Home$|^End$/.test(e.key)) set(false); });
  });
  list.addEventListener('focusin', () => { focus = true; sync(); });
  list.addEventListener('focusout', e => { if (!list.contains(e.relatedTarget)) { focus = false; sync(); } });
  document.addEventListener('visibilitychange', sync);
  if (btn) {
    btn.hidden = false;
    btn.addEventListener('click', () => set(stopped));
  }
  new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; sync(); }, { threshold: 0.3 }).observe(board);
  set(true);
}

boards();
document.querySelectorAll('[role="tablist"][data-rotate]').forEach(rotate);
document.querySelectorAll('[data-lc]').forEach(lineChart);
document.querySelectorAll('[data-dist]').forEach(dist);
document.querySelectorAll('[data-confirm-loop]').forEach(confirmLoop);
