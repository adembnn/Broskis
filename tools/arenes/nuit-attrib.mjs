// Attribue les appels de dessin réels par image (renderer.info) : tout, sans ombres, sans combattants, sans accessoires, sans anneau, sans effets. Usage : node tools/arenes/nuit-attrib.mjs [D|ref] [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'D', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, deviceScaleFactor: 2.8125, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.__bot?.simHuman?.(true, 7); window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded !== false, null, { timeout: 120000 });
if (V !== 'ref') await page.waitForFunction(() => !!window.__nuitDecor, null, { timeout: 60000 });
await new Promise((r) => setTimeout(r, 4000));
const out = await page.evaluate(async () => {
  const r = window.ctx.three.renderer, sc = window.ctx.three.scene; r.info.autoReset = false;
  const orig = r.render.bind(r); let calls = 0; r.render = (s, c) => { r.info.reset(); const o = orig(s, c); calls += r.info.render.calls; return o; };
  const mesure = async (nom) => { calls = 0; const frames = []; for (let i = 0; i < 20; i++) { await new Promise((ok) => requestAnimationFrame(ok)); frames.push(calls); calls = 0; } frames.sort((a, b) => a - b); return { nom, p50: frames[10], max: frames[19] }; };
  const res = [await mesure('tout')];
  const cache = (pred, nom) => { const l = []; sc.traverse((o) => { if (pred(o) && o.visible) { l.push(o); o.visible = false; } }); return mesure(nom).then((m) => { for (const o of l) o.visible = true; return m; }); };
  const top = (o) => o.parent === sc;
  res.push(await cache((o) => top(o) && o.name.startsWith('fighter-'), 'sans combattants'));
  res.push(await cache((o) => top(o) && /^(lperf|latk|lfx|la-)/.test(o.name) || (top(o) && (o.isPoints)), 'sans effets (latk, lperf, Points)'));
  res.push(await cache((o) => o.name.startsWith('piece-'), 'sans accessoires physiques'));
  res.push(await cache((o) => o.name === 'nuit-decor' || o.name === 'nuit-rig', 'sans anneau ni rig'));
  const sm = r.shadowMap.enabled; r.shadowMap.enabled = false; res.push(await mesure('sans ombres')); r.shadowMap.enabled = sm;
  const noms = {}; sc.children.forEach((o) => { noms[o.name || o.type] = (noms[o.name || o.type] || 0) + 1; });
  return { res, enfants: noms };
});
console.log(V, JSON.stringify(out.res)); console.log(JSON.stringify(out.enfants));
await browser.close();
