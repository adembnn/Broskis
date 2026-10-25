// Preuve du lot robustesse (reports/R7-defauts-avant-store.md, défauts 24, 7, 32, 34, 35, 13), en Pixel 7 émulé.
// Usage : node tools/playtest/robustesse.mjs [url]   (serveur Vite déjà lancé, par défaut http://localhost:5184)
// Sort en erreur (code 1) si un contrôle échoue. Captures et resume.json dans reports/playtest/robustesse/.
import { chromium } from 'playwright';
import { PIXEL7, axeDir, capture, ecrireResume, dort } from './lib.mjs';

const URL_JEU = process.argv[2] || 'http://localhost:5184';
const dir = axeDir('robustesse');
const resultats = [];
let echecs = 0;
const verifier = (nom, ok, detail) => {
  resultats.push({ nom, ok, detail });
  if (!ok) echecs++;
  console.log(`${ok ? 'OK  ' : 'ECHEC'} ${nom} · ${typeof detail === 'string' ? detail : JSON.stringify(detail)}`);
};

const browser = await chromium.launch({
  headless: true,
  args: ['--ignore-gpu-blocklist', '--enable-webgl', '--use-angle=default', '--autoplay-policy=no-user-gesture-required',
    '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'],
});
const DESKTOP = { viewport: { width: 1280, height: 720 } };
const requetesGoogle = [];
const requetesPolices = [];

// Nom de puce imposé (WEBGL_debug_renderer_info) : le palier se choisit d'après lui.
const SIMULER_PUCE = (nom) => {
  for (const C of [WebGLRenderingContext, WebGL2RenderingContext]) {
    const natif = C.prototype.getParameter;
    C.prototype.getParameter = function (p) { return p === 0x9246 || p === 0x1F01 ? nom : natif.call(this, p); };
  }
};

async function ouvrir(contexte, { initScript, initArg } = {}) {
  const context = await browser.newContext(contexte);
  if (initScript) await context.addInitScript(initScript, initArg);
  const page = await context.newPage();
  const consoles = [];
  page.on('console', (m) => consoles.push(`${m.type()} ${m.text()}`));
  page.on('pageerror', (e) => consoles.push(`pageerror ${e}`));
  page.on('request', (r) => {
    const u = r.url();
    if (/fonts\.googleapis|gstatic/.test(u)) requetesGoogle.push(u);
    if (/\/fonts\/.+\.woff2/.test(u)) requetesPolices.push(u);
  });
  await page.goto(URL_JEU, { waitUntil: 'load', timeout: 120000 });
  return { context, page, consoles };
}

const premierPalier = (consoles) => consoles.find((l) => l.includes('[qualité] palier'))?.match(/palier (\w+)/)?.[1] ?? null;
async function attendrePalier(consoles) {
  for (let i = 0; i < 600 && !premierPalier(consoles); i++) await dort(100);
  return premierPalier(consoles);
}

try {
  // 1. Défaut 24 : palier de départ. Pixel 7 avec une puce Adreno → bas ; PC inchangé (NVIDIA → haut, Iris → moyen).
  const mobile = await ouvrir(PIXEL7, { initScript: SIMULER_PUCE, initArg: 'ANGLE (Qualcomm, Adreno (TM) 730, OpenGL ES 3.2)' });
  const { page, consoles } = mobile;
  await page.waitForFunction(() => window.gameHooks && window.ctx?.state, null, { timeout: 120000 });
  const palierMobile = await attendrePalier(consoles);
  const q = await page.evaluate(() => ({ mobile: window.__qualite?.mobile, gpu: window.__qualite?.gpu }));
  verifier('Défaut 24 · Pixel 7 (Adreno) part en bas', palierMobile === 'bas' && q.mobile === true, { palier: palierMobile, ...q });
  for (const [puce, attendu] of [['NVIDIA GeForce RTX 5060', 'haut'], ['Intel(R) Iris(R) Xe Graphics', 'moyen']]) {
    const pc = await ouvrir(DESKTOP, { initScript: SIMULER_PUCE, initArg: puce });
    const p = await attendrePalier(pc.consoles);
    const m = await pc.page.evaluate(() => window.__qualite?.mobile);
    verifier(`Défaut 24 · PC inchangé (${puce})`, p === attendu && m === false, { palier: p, mobile: m });
    await pc.context.close();
  }

  // 2. Défaut 32 : polices locales chargées, aucune requête Google.
  await page.evaluate(() => document.fonts.ready);
  await dort(1500);
  const polices = await page.evaluate(async () => {
    await Promise.all([document.fonts.load('400 20px "Lilita One"'), document.fonts.load('800 20px "Nunito"')]);
    return { lilita: document.fonts.check('400 20px "Lilita One"'), nunito: document.fonts.check('800 20px "Nunito"'),
      charges: [...document.fonts].filter((f) => f.status === 'loaded').map((f) => `${f.family} ${f.weight}`) };
  });
  verifier('Défaut 32 · polices chargées depuis public/fonts', polices.lilita && polices.nunito && requetesPolices.length > 0,
    { ...polices, fichiers: [...new Set(requetesPolices.map((u) => u.split('/').pop()))] });

  // 3. Défaut 7 : page cachée → realTime figé, audio suspendu ; retour → reprise sans grand pas de temps.
  await page.evaluate(() => {
    window.__testAudio = new AudioContext();
    window.__pasMax = 0;
    window.ctx.loop.addSystem('test-robustesse', (_dt, real) => { window.__pasMax = Math.max(window.__pasMax, real); }, 9999);
    let cache = false;
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => cache });
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => (cache ? 'hidden' : 'visible') });
    window.__cacher = (v) => { cache = v; document.dispatchEvent(new Event('visibilitychange')); };
  });
  await page.evaluate(() => window.__testAudio.resume());
  await dort(500);
  const avant = await page.evaluate(() => ({ t: window.ctx.loop.realTime, audio: window.__testAudio.state }));
  await page.evaluate(() => window.__cacher(true));
  await dort(300);
  const debutCache = await page.evaluate(() => ({ t: window.ctx.loop.realTime, audio: window.__testAudio.state, paused: window.ctx.loop.paused }));
  await dort(3000);
  const finCache = await page.evaluate(() => ({ t: window.ctx.loop.realTime, time: window.ctx.loop.time }));
  verifier('Défaut 7 · realTime figé pendant 3 s cachée', Math.abs(finCache.t - debutCache.t) < 1e-9 && debutCache.paused,
    { avant: +avant.t.toFixed(3), debutCache: +debutCache.t.toFixed(3), finCache: +finCache.t.toFixed(3) });
  verifier('Défaut 7 · audio suspendu en arrière-plan', avant.audio === 'running' && debutCache.audio === 'suspended',
    { avant: avant.audio, cache: debutCache.audio });
  await page.evaluate(() => { window.__pasMax = 0; window.__cacher(false); });
  await dort(1500);
  const apres = await page.evaluate(() => ({ t: window.ctx.loop.realTime, pasMax: window.__pasMax, audio: window.__testAudio.state, paused: window.ctx.loop.paused }));
  verifier('Défaut 7 · reprise : la boucle repart, pas de grand pas, audio relancé',
    apres.t > finCache.t + 0.5 && apres.pasMax <= 0.05 && apres.audio === 'running' && !apres.paused,
    { realTimeApres: +apres.t.toFixed(3), pasMaxS: +apres.pasMax.toFixed(4), audio: apres.audio });

  // 4. Défaut 34 : erreur forcée → message joueur court + bouton qui recharge ; détail dans console.error.
  await page.evaluate(() => setTimeout(() => { throw new Error('erreur forcée par robustesse.mjs'); }, 0));
  await page.waitForSelector('#bootError:not([hidden])', { timeout: 5000 });
  const msg = await page.evaluate(() => {
    const el = document.querySelector('#bootError');
    const b = el.querySelector('button');
    const r = el.getBoundingClientRect();
    return { texte: el.innerText, panne: el.dataset.panne, bouton: b?.textContent, dansEcran: r.bottom <= innerHeight && r.top >= 0 };
  });
  await capture(page, dir, 'erreur-propre-pixel7');
  const propre = !/stack|Error:|\bat \S+:\d+|\.ts\b|forcée/.test(msg.texte) && /something broke/i.test(msg.texte);
  const detailConsole = consoles.some((l) => l.startsWith('error') && l.includes('erreur forcée'));
  verifier('Défaut 34 · message joueur propre, détail en console', msg.panne === 'erreur' && propre && msg.bouton === 'Reload' && msg.dansEcran && detailConsole,
    { texte: msg.texte.replace(/\n+/g, ' / '), bouton: msg.bouton, detailConsole });
  await Promise.all([page.waitForEvent('load', { timeout: 120000 }), page.click('#bootError button')]);
  const recharge = await page.evaluate(() => document.querySelector('#bootError').hidden);
  verifier('Défaut 34 · le bouton recharge la page', recharge === true, 'page rechargée, message disparu');

  // 6. Défaut 13 : viewport et variables --safe-*.
  const vp = await page.evaluate(() => ({
    meta: document.querySelector('meta[name=viewport]')?.content,
    safe: ['top', 'right', 'bottom', 'left'].map((c) => getComputedStyle(document.documentElement).getPropertyValue(`--safe-${c}`).trim()),
    touch: getComputedStyle(document.documentElement).touchAction,
  }));
  verifier('Défaut 13 · viewport-fit=cover, zoom bloqué, --safe-* définies',
    /viewport-fit=cover/.test(vp.meta) && /user-scalable=no/.test(vp.meta) && vp.safe.every((v) => v !== '') && /pan-x pan-y/.test(vp.touch), vp);
  await mobile.context.close();

  // 5. Défaut 35 : sans WebGL2 → message clair.
  const sansGl = await ouvrir(PIXEL7, {
    initScript: () => {
      const natif = HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext = function (type, ...r) { return type === 'webgl2' ? null : natif.call(this, type, ...r); };
    },
  });
  await sansGl.page.waitForSelector('#bootError:not([hidden])', { timeout: 30000 });
  const gl = await sansGl.page.evaluate(() => ({ texte: document.querySelector('#bootError').innerText, panne: document.querySelector('#bootError').dataset.panne }));
  await capture(sansGl.page, dir, 'sans-webgl2-pixel7');
  verifier('Défaut 35 · sans WebGL2, message clair', gl.panne === 'webgl' && /WebGL 2/.test(gl.texte) && !/Error|stack/.test(gl.texte),
    { texte: gl.texte.replace(/\n+/g, ' / ') });
  await sansGl.context.close();

  verifier('Défaut 32 · zéro requête vers fonts.googleapis / gstatic (toutes les pages)', requetesGoogle.length === 0, { requetes: requetesGoogle });
} catch (e) {
  verifier('déroulé du script', false, String(e));
} finally {
  await browser.close();
}

ecrireResume(dir, { url: URL_JEU, date: new Date().toISOString(), echecs, resultats });
console.log(`\n${resultats.length - echecs}/${resultats.length} contrôles verts · captures : reports/playtest/robustesse/`);
process.exit(echecs ? 1 : 0);
