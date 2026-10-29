// Reproduit le test de perf « palier automatique » du Local Kid contre le Knight et NOTE LE PALIER (fiche #37).
// Constat de départ (fiche #36) : en palier automatique, 3 passages héros sur 3 étaient en charge haute (~58 000 triangles) contre 1 Knight sur 3.
// Ici : N passages de chaque, entrelacés, machine au repos, build de production (`vite preview`), profil Galaxy A55, fenêtre réelle ;
// à chaque passage on lit le palier de qualité (`window.__qualite`) à 3 moments : page prête, début du combat, fin ; on compte les triangles par image.
//   node tools/heros/perf-palier.mjs [--n 3] [--secs 20] [--out reports/heros/perf-palier.txt]
import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { writeFileSync } from 'node:fs';

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const N = +opt('--n', 3), SECS = +opt('--secs', 20), PORT = 4183;
const base = `http://localhost:${PORT}/`;
const up = async () => { try { return (await fetch(base)).ok; } catch { return false; } };
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', 'preview', '--port', String(PORT), '--strictPort'], { stdio: 'ignore' });
for (let i = 0; i < 60 && !(await up()); i++) await new Promise((r) => setTimeout(r, 500));
const A55 = { viewport: { width: 832, height: 384 }, deviceScaleFactor: 2.8125, isMobile: true, hasTouch: true,
  userAgent: 'Mozilla/5.0 (Linux; Android 14; SM-A556B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36' };
const browser = await chromium.launch({ headless: false, args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'] });
const rows = [];
for (let i = 0; i < N; i++) {
  for (const hero of ['knight', 'localkid']) {
    const ctx = await browser.newContext(A55);
    const page = await ctx.newPage();
    const t0 = Date.now();
    await page.goto(hero === 'knight' ? base : `${base}?hero=localkid`, { waitUntil: 'load', timeout: 120000 });
    await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state && window.__qualite, null, { timeout: 120000 });
    const q = () => page.evaluate(() => { const g = window.__qualite.getQuality(); return `${g.active}${g.scale < 1 ? '@' + g.scale : ''}|banc=${window.__qualite.banc == null ? '-' : window.__qualite.banc.toFixed(2)}`; });
    const q1 = await q(); const tReady = Date.now() - t0;
    await page.evaluate(() => {
      window.__tr = []; const r = window.ctx.three.renderer; r.info.autoReset = false; const orig = r.render.bind(r); let acc = 0;
      r.render = (s, c) => { r.info.reset(); const out = orig(s, c); acc += r.info.render.triangles; return out; };
      const loop = () => { window.__tr.push(acc); acc = 0; requestAnimationFrame(loop); }; requestAnimationFrame(loop);
      window.__bot?.simHuman?.(true, 7); window.gameHooks.setSeed(7);
      window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'archipel' });
    });
    await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
    const q2 = await q();
    await page.waitForTimeout(3000);
    await page.evaluate(() => { window.__tr.length = 0; });
    await page.waitForTimeout(SECS * 1000);
    const q3 = await q();
    const tris = await page.evaluate(() => { const a = [...window.__tr].sort((x, y) => x - y); return { p50: a[a.length >> 1], p95: a[Math.floor(a.length * 0.95)], n: a.length }; });
    const line = `${hero.padEnd(9)} run ${i + 1} : palier page prete ${q1} (apres ${tReady} ms) | debut du combat ${q2} | fin ${q3} | triangles p50 ${tris.p50} p95 ${tris.p95} (${tris.n} images)`;
    console.log(line); rows.push(line);
    await ctx.close();
  }
}
await browser.close(); server.kill();
if (args.includes('--out')) writeFileSync(opt('--out', 'reports/heros/perf-palier.txt'), rows.join('\n') + '\n');
