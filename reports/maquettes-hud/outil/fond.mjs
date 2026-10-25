// Capture un fond de combat propre (HUD du jeu masqué par CSS injecté, code du jeu intact)
// à 915x412 et 640x360, et extrait les vrais portraits et stickers d'armes en PNG.
// Lancer depuis la racine : node reports/maquettes-hud/outil/fond.mjs (serveur de dev sur 5173).
import { chromium } from 'playwright';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';

const DIR = join(import.meta.dirname, '..');
const UA = 'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Mobile Safari/537.36';
const dort = (ms) => new Promise((r) => setTimeout(r, ms));
const browser = await chromium.launch({ args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default'] });

for (const [w, h, nom] of [[915, 412, 'fond.png'], [640, 360, 'fond-640.png']]) {
  const context = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: UA });
  const page = await context.newPage();
  await page.goto('http://localhost:5173/', { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
  await dort(800);
  await page.evaluate(() => window.gameHooks.startMatch({ vsAI: true, difficulty: 'easy', map: 'archipel', seed: 42 }));
  await page.waitForFunction(() => window.ctx.state.phase === 'fight', null, { timeout: 60000 }).catch(() => {});
  await dort(5500); // laisse passer READY / GO
  if (nom === 'fond.png') {
    // Extraction des vraies images : portraits et stickers d'armes.
    const imgs = await page.evaluate(async () => {
      const toData = async (img) => {
        if (!img) return null;
        if (img.src.startsWith('data:')) return img.src;
        const c = document.createElement('canvas');
        await img.decode().catch(() => {});
        c.width = img.naturalWidth; c.height = img.naturalHeight;
        c.getContext('2d').drawImage(img, 0, 0);
        return c.toDataURL('image/png');
      };
      const out = {};
      const plates = document.querySelectorAll('.plate');
      out.p1 = await toData(plates[0]?.querySelector('img'));
      out.p2 = await toData(plates[1]?.querySelector('img'));
      const arts = document.querySelectorAll('.half.p1 .wcard-art');
      for (let i = 0; i < arts.length; i++) {
        const n = arts[i].querySelector('img, canvas');
        out['arme' + (i + 1)] = n ? (n.tagName === 'CANVAS' ? n.toDataURL('image/png') : await toData(n)) : null;
      }
      out.noms = [...document.querySelectorAll('.half.p1 .wcard-name')].map((e) => e.textContent);
      out.persos = [...document.querySelectorAll('.plate-name')].map((e) => e.textContent);
      return out;
    });
    for (const [k, v] of Object.entries(imgs)) {
      if (typeof v === 'string' && v.startsWith('data:image/png')) writeFileSync(join(DIR, 'assets', `${k}.png`), Buffer.from(v.split(',')[1], 'base64'));
    }
    console.log('noms', imgs.noms, imgs.persos, Object.keys(imgs).filter((k) => imgs[k]));
  }
  await page.addStyleTag({ content: '.hud-root, .touch-root, [class*="commentary"] { display: none !important; }' });
  await dort(300);
  await page.screenshot({ path: join(DIR, nom) });
  await context.close();
}
await browser.close();
