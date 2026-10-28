// Combien de passes de rendu par image, et ce qu'elles dessinent (comme le compteur de telephone.mjs). Usage : node tools/arenes/nuit-passes.mjs D [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'D', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, deviceScaleFactor: 2.8125, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.__bot?.simHuman?.(true, 7); window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded !== false, null, { timeout: 120000 });
if (V !== 'ref') await page.waitForFunction(() => !!window.__nuitDecor, null, { timeout: 60000 });
await new Promise((r) => setTimeout(r, 4000));
const out = await page.evaluate(() => new Promise((ok) => {
  const r = window.ctx.three.renderer; r.info.autoReset = false; const orig = r.render.bind(r); const frames = []; let cur = [];
  r.render = (s, c) => { r.info.reset(); const rt = r.getRenderTarget(); const o = orig(s, c); cur.push(`${rt ? rt.width + 'x' + rt.height : 'ecran'} ${r.info.render.calls}c ${r.info.render.triangles}t`); return o; };
  let n = 0; const f = () => { frames.push(cur); cur = []; if (++n < 6) requestAnimationFrame(f); else { r.render = orig; ok(frames.slice(1)); } }; requestAnimationFrame(f);
}));
console.log(V, JSON.stringify(out, null, 0));
await browser.close();
