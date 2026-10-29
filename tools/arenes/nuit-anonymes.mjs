// Liste les maillages visibles sans nom (et les Points) de la scène : parent, géométrie, sommets, ombre, boîte englobante. Usage : node tools/arenes/nuit-anonymes.mjs [D|ref] [port]
import { chromium } from 'playwright';
const V = process.argv[2] ?? 'D', PORT = process.argv[3] ?? '5201';
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });
const page = await (await browser.newContext({ viewport: { width: 832, height: 384 }, isMobile: true, hasTouch: true })).newPage();
await page.goto(`http://localhost:${PORT}/?map=pool&demo=1&fond=c4${V === 'ref' ? '' : '&nuit=' + V}`, { waitUntil: 'load' });
await page.waitForFunction(() => window.gameHooks && window.ctx && window.ctx.state, null, { timeout: 120000 });
await page.evaluate(() => { window.gameHooks.setSeed(7); window.gameHooks.startMatch({ vsAI: true, difficulty: 'medium', map: 'pool' }); });
await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 120000 });
await page.waitForFunction(() => window.__mapInfo?.()?.loaded !== false, null, { timeout: 120000 });
await new Promise((r) => setTimeout(r, 4000));
const out = await page.evaluate(() => {
  const rows = [];
  window.ctx.three.scene.traverse((o) => {
    if (!(o.isMesh || o.isPoints) || !o.visible || o.name) return;
    for (let p = o.parent; p; p = p.parent) if (!p.visible) return;
    let chain = []; for (let p = o.parent; p && chain.length < 3; p = p.parent) chain.push(p.name || p.type);
    const g = o.geometry; const n = g.attributes.position.count;
    rows.push(`${o.type} v=${n} tri=${g.index ? g.index.count / 3 : n / 3} ombre=${o.castShadow} outline=${!!o.userData.isOutline} parents=${chain.join('<')} mat=${o.material?.type}/${o.material?.name || ''}`);
  });
  return rows;
});
console.log(out.join('\n'));
await browser.close();
