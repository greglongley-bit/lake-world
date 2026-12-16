const { chromium } = require('playwright');
// target wall-clock times, as seconds after the run started at 18:46:19 on 9th November
const targets = { early: 600, tv_first_on: 35290, tv_sonnet: 56200, late: 105600 };
function wallSec(label) { // "04:48:54 AM (..)" -> seconds since 18:46:19 day 1
  const m = label.match(/(\d+):(\d+):(\d+) (AM|PM)/); if (!m) return null;
  let h = +m[1] % 12 + (m[4] === 'PM' ? 12 : 0); const s = h * 3600 + (+m[2]) * 60 + (+m[3]);
  const start = 18 * 3600 + 46 * 60 + 19; let d = s - start; return d;
}
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-webgl', '--ignore-gpu-blocklist'] });
  const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
  await p.goto('https://lake.aibigbrotherchat.com/', { waitUntil: 'domcontentloaded', timeout: 60000 });
  await p.waitForTimeout(18000);
  const setT = async (t) => { await p.evaluate((t) => { const s = document.getElementById('tl-range'); s.value = String(t); s.dispatchEvent(new Event('input', { bubbles: true })); s.dispatchEvent(new Event('change', { bubbles: true })); }, t); await p.waitForTimeout(2500); return await p.evaluate(() => document.getElementById('tl-time').innerText); };
  for (const [name, tgt] of Object.entries(targets)) {
    let guess = tgt, lab = '';
    for (let i = 0; i < 4; i++) {
      lab = await setT(guess);
      let w = wallSec(lab); if (w === null) break;
      // resolve the day: pick the day offset that puts w closest to the target
      let best = w; for (const k of [-1, 0, 1, 2]) { const c = w + k * 86400; if (Math.abs(c - tgt) < Math.abs(best - tgt)) best = c; }
      const err = best - tgt; if (Math.abs(err) < 20) break; guess -= err;
    }
    await p.waitForTimeout(9000);
    lab = await p.evaluate(() => document.getElementById('tl-time').innerText);
    console.log(name, 'slider', Math.round(guess), '->', lab);
    await p.screenshot({ path: 'shot_' + name + '.png', clip: { x: 0, y: 0, width: 1066, height: 836 } });
  }
  await b.close();
})();
