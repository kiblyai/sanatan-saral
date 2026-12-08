import { speak, sfx } from '../audio.js';
import { t } from '../i18n.js';
import { esc, sample, starsFromMistakes } from '../util.js';

// Level type "paper": exam-style writing. The child writes the answer in a notebook, taps
// Check, sees the model answer and marks themself. Items: q = question, task = what to do,
// a = model answer.
export default function paper(kit, level) {
  const items = sample(level.items, level.count || level.items.length);
  let i = 0;
  let right = 0;

  function show() {
    const item = items[i];
    kit.body.innerHTML = `
      <p class="q-prompt">${t('paperN', { n: i + 1, total: items.length })} · <span class="deva">${esc(item.task)}</span></p>
      <div class="q-card">
        <p class="q-prompt big deva">${esc(item.q)}</p>
        <button class="say-btn" type="button" data-say>🔊 ${t('listen')}</button>
      </div>
      <p class="muted center">✏️ ${t('paperWrite')}</p>`;
    kit.foot.innerHTML = `<div class="fix"><span></span><button class="btn btn-primary" type="button" data-check>${t('paperCheck')}</button></div>`;
    kit.body.querySelector('[data-say]').onclick = () => speak(item.q.replace('____', '…'));
    kit.foot.querySelector('[data-check]').onclick = reveal;
  }

  function reveal() {
    const item = items[i];
    sfx('tap');
    kit.body.insertAdjacentHTML('beforeend', `
      <div class="q-card paper-ans">
        <small class="muted">${t('paperModel')}</small>
        <p class="q-prompt big deva">${esc(item.a)}</p>
      </div>`);
    speak(item.a);
    kit.foot.innerHTML = `
      <div class="talk-actions row">
        <button class="btn btn-primary" type="button" data-ok>✅ ${t('paperGotIt')}</button>
        <button class="btn btn-ghost" type="button" data-no>✏️ ${t('paperFix')}</button>
      </div>`;
    kit.foot.querySelector('[data-ok]').onclick = () => { right++; kit.right(); next(); };
    kit.foot.querySelector('[data-no]').onclick = () => { kit.wrong(); next(); };
  }

  function next() {
    i++;
    kit.progress(i / items.length);
    if (i < items.length) return kit.later(show, 500);
    kit.finish({ stars: starsFromMistakes(kit.stats.mistakes), correct: right, total: items.length, score: right });
  }

  show();
}
