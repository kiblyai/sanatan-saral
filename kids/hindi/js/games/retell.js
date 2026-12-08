import { speak, sfx, stopSpeech } from '../audio.js';
import { t } from '../i18n.js';
import { esc, shuffle, starsFromMistakes } from '../util.js';

// Level type "retell": storytelling practice for the class exam, in four steps that follow
// the marking scheme: 1 characters (पात्र), 2 setting (स्थान), 3 main events in order
// (मुख्य घटनाएँ), 4 tell the whole story aloud within 5 minutes, then a self-check that
// includes grammar (व्याकरण). Recording stays on the device, as in the talk game.
const LIMIT = 300; // seconds

const canRecord = () =>
  !!(window.isSecureContext && navigator.mediaDevices?.getUserMedia && window.MediaRecorder);

export default function retell(kit, level) {
  const r = level.retell;
  const STEPS = 4;
  let step = 0;
  let stream = null;
  let recorder = null;
  let clipUrl = null;
  let clip = null;
  let tick = null;

  function release() {
    if (tick) clearInterval(tick);
    tick = null;
    try {
      if (recorder && recorder.state === 'recording') recorder.stop();
    } catch (e) { /* already stopped */ }
    if (stream) stream.getTracks().forEach((tr) => tr.stop());
    stream = null;
    if (clip) clip.pause();
    clip = null;
  }
  kit.onCleanup(() => {
    release();
    if (clipUrl) URL.revokeObjectURL(clipUrl);
  });

  const head = (n, title) => `<p class="q-prompt">${t('stepN', { n, total: STEPS })} · <span class="deva">${title}</span></p>`;

  // ---- 1. characters: tap all of them, none of the strangers ----
  function chars() {
    const want = new Set(r.chars);
    const found = new Set();
    const all = shuffle([...r.chars, ...r.charX]);
    kit.body.innerHTML = `
      ${head(1, 'पात्र')}
      <div class="q-card">
        <p class="deva q-prompt">${t('tellChars')}</p>
        <div class="chips-line">${all.map((c, k) => `<button class="wchip deva" type="button" data-k="${k}">${esc(c)}</button>`).join('')}</div>
        <small class="muted" data-left>${t('spotFind', { n: want.size })}</small>
      </div>`;
    kit.foot.innerHTML = '';
    const left = kit.body.querySelector('[data-left]');
    kit.body.querySelectorAll('.wchip').forEach((b) => {
      b.onclick = () => {
        const c = all[Number(b.dataset.k)];
        if (found.has(c)) return;
        if (want.has(c)) {
          found.add(c);
          b.classList.add('good');
          kit.right({ quiet: found.size < want.size });
          const n = want.size - found.size;
          left.textContent = n ? t('spotFind', { n }) : '✅';
          if (!n) kit.later(() => nextStep(setting), 900);
        } else {
          kit.wrong();
          b.classList.add('bad');
          kit.later(() => b.classList.remove('bad'), 450);
        }
      };
    });
  }

  // ---- 2. setting ----
  function setting() {
    const opts = shuffle([r.setting.a, ...r.setting.x]);
    kit.body.innerHTML = `
      ${head(2, 'स्थान')}
      <p class="q-prompt">${t('tellWhere')}</p>
      <div class="opts">${opts.map((o) => `<button class="opt deva" type="button" data-o="${esc(o)}">${esc(o)}</button>`).join('')}</div>`;
    kit.foot.innerHTML = '';
    let done = false;
    kit.body.querySelectorAll('[data-o]').forEach((b) => {
      b.onclick = () => {
        if (done) return;
        if (b.dataset.o === r.setting.a) {
          done = true;
          b.classList.add('good');
          kit.right();
          kit.later(() => nextStep(events), 900);
        } else {
          kit.wrong();
          b.classList.add('bad');
          b.disabled = true;
        }
      };
    });
  }

  // ---- 3. main events in order ----
  function events() {
    const pool = shuffle(r.events.map((e, k) => ({ e, k })));
    if (pool.every((p, idx) => p.k === idx)) pool.push(pool.shift());
    let placed = 0;
    function paint() {
      kit.body.innerHTML = `
        ${head(3, 'मुख्य घटनाएँ')}
        <p class="q-prompt">${t('tellOrder')}</p>
        <ol class="ev-done">${r.events.slice(0, placed).map((e) => `<li class="deva">${esc(e)}</li>`).join('')}</ol>
        <div class="ev-pool">${pool.map((p) => `<button class="ev-card deva" type="button" data-k="${p.k}">${esc(p.e)}</button>`).join('')}</div>`;
      kit.body.querySelectorAll('[data-k]').forEach((b) => {
        b.onclick = () => {
          const k = Number(b.dataset.k);
          if (k === placed) {
            placed++;
            pool.splice(pool.findIndex((p) => p.k === k), 1);
            kit.right({ quiet: placed < r.events.length });
            if (placed === r.events.length) {
              paint();
              kit.later(() => nextStep(tell), 1100);
            } else paint();
          } else {
            kit.wrong();
            b.classList.add('bad');
            kit.later(() => b.classList.remove('bad'), 450);
          }
        };
      });
    }
    kit.foot.innerHTML = '';
    paint();
  }

  // ---- 4. tell it aloud, timed; then tick the four marking points ----
  function tell() {
    release();
    let secs = 0;
    const micOk = canRecord();
    kit.body.innerHTML = `
      ${head(4, 'कहानी सुनाओ')}
      <div class="q-card tell-card">
        <p class="q-prompt">${t('tellNow')}</p>
        <details class="tell-notes">
          <summary>📝 ${t('tellNotes')}</summary>
          <p class="deva"><b>पात्र:</b> ${esc(r.chars.join(', '))}</p>
          <p class="deva"><b>स्थान:</b> ${esc(r.setting.a)}</p>
          <ol class="deva">${r.events.map((e) => `<li>${esc(e)}</li>`).join('')}</ol>
          <p class="deva"><b>सीख:</b> ${esc(r.lesson)}</p>
        </details>
        <p class="muted">${t('tellStarters')}</p>
        <div class="goal-chips">${r.starters.map((s) => `<span class="goal deva">${esc(s)}</span>`).join('')}</div>
        <p class="muted">✏️ ${t('tellGrammar')}</p>
        <div class="tell-clock" aria-live="off"><b data-clock>0:00</b> / 5:00</div>
        <div class="talk-actions" data-act>
          <button class="btn btn-primary btn-big" type="button" data-go>${micOk ? `🎙️ ${t('tellStartRec')}` : `⏱️ ${t('tellStart')}`}</button>
        </div>
      </div>`;
    kit.foot.innerHTML = '';
    const clockEl = kit.body.querySelector('[data-clock]');
    const act = kit.body.querySelector('[data-act]');
    const fmt = (n) => `${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`;

    function startClock() {
      tick = setInterval(() => {
        secs++;
        clockEl.textContent = fmt(secs);
        clockEl.classList.toggle('late', secs > LIMIT - 30);
        if (secs >= LIMIT) stop();
      }, 1000);
    }
    function stop() {
      if (tick) clearInterval(tick);
      tick = null;
      if (recorder && recorder.state === 'recording') recorder.stop();
      else check(secs);
    }
    async function begin() {
      stopSpeech();
      if (micOk) {
        try {
          stream = await navigator.mediaDevices.getUserMedia({ audio: true });
          const chunks = [];
          recorder = new MediaRecorder(stream);
          recorder.ondataavailable = (ev) => { if (ev.data.size) chunks.push(ev.data); };
          recorder.onstop = () => {
            if (stream) stream.getTracks().forEach((tr) => tr.stop());
            stream = null;
            if (clipUrl) URL.revokeObjectURL(clipUrl);
            clipUrl = chunks.length ? URL.createObjectURL(new Blob(chunks, { type: recorder.mimeType || 'audio/webm' })) : null;
            check(secs);
          };
          recorder.start();
        } catch (e) {
          recorder = null; // no microphone: the timer still works
        }
      }
      act.innerHTML = `<button class="btn btn-big rec-live" type="button" data-stop>⏹️ ${t('tellDone')}</button>`;
      act.querySelector('[data-stop]').onclick = stop;
      startClock();
    }
    act.querySelector('[data-go]').onclick = begin;
  }

  function check(secs) {
    const marks = [
      ['पात्र', t('tellMarkChars')],
      ['स्थान', t('tellMarkPlace')],
      ['मुख्य घटनाएँ', t('tellMarkEvents')],
      ['व्याकरण', t('tellMarkGrammar')],
    ];
    const ticked = new Set();
    const timeNote = secs < 60 ? t('tellShort') : secs > LIMIT - 1 ? t('tellLong') : t('tellTimeOk', { m: Math.floor(secs / 60), s: secs % 60 });
    kit.body.innerHTML = `
      ${head(4, 'अपनी जाँच करो')}
      <div class="q-card">
        <p class="q-prompt">⏱️ ${timeNote}</p>
        ${clipUrl ? `<button class="btn btn-ghost btn-sm" type="button" data-mine>▶️ ${t('myVoice')}</button>` : ''}
        <p class="q-prompt">${t('tellTick')}</p>
        <div class="tick-list">${marks.map(([h, d], k) => `
          <button class="tick" type="button" data-m="${k}" aria-pressed="false"><b class="deva">${h}</b><small>${d}</small></button>`).join('')}</div>
      </div>`;
    kit.foot.innerHTML = `<div class="fix"><span></span><button class="btn btn-primary" type="button" data-fin>${t('next')} →</button></div>`;
    const mine = kit.body.querySelector('[data-mine]');
    if (mine) mine.onclick = () => { stopSpeech(); if (clip) clip.pause(); clip = new Audio(clipUrl); clip.play().catch(() => {}); };
    kit.body.querySelectorAll('[data-m]').forEach((b) => {
      b.onclick = () => {
        const k = Number(b.dataset.m);
        if (ticked.has(k)) ticked.delete(k); else ticked.add(k);
        b.setAttribute('aria-pressed', String(ticked.has(k)));
        sfx('tap');
      };
    });
    kit.foot.querySelector('[data-fin]').onclick = () => {
      // Each marking point the child could not tick counts as one slip; so does a very short telling.
      kit.stats.mistakes += marks.length - ticked.size + (secs < 60 ? 1 : 0);
      release();
      kit.progress(1);
      kit.finish({
        stars: starsFromMistakes(kit.stats.mistakes),
        correct: ticked.size,
        total: marks.length,
        score: ticked.size,
      });
    };
  }

  function nextStep(fn) {
    step++;
    kit.progress(step / STEPS);
    fn();
  }

  kit.later(() => speak(r.ch.title), 300);
  chars();
}
