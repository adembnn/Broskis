// Découpe les planches d'icônes : fond uni retiré par remplissage depuis les bords,
// composantes connexes triées en ordre de lecture (ligne puis colonne), recadrage serré + 4 px.
// Sortie : reports/boutons-hud/img/<style>/<nom>.png et <style>-decoupe.png (planche de contrôle).
import { chromium } from 'playwright';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const BASE = join(dirname(fileURLToPath(import.meta.url)), '..', '..', 'reports', 'boutons-hud');
const PLANCHES = [
  { src: 'a-objets', noms: ['fire', 'jump', 'block', 'bro-pret', 'canard', 'poele', 'banane', 'bro-charge'] },
  { src: 'b-capsules', noms: ['fire', 'jump', 'block', 'bro-pret', 'canard', 'poele', 'banane', 'bro-charge'] },
  { src: 'c-tampons', noms: ['fire', 'jump', 'block', 'bro-pret', 'canard', 'poele', 'banane', 'bro-charge'] },
  { src: 'd-arcade', noms: ['fire', 'jump', 'block', 'bro-pret', 'canard', 'poele', 'banane', 'bro-charge'] },
  { src: 'e-stickers', noms: ['fire', 'jump', 'block', 'bro-pret', 'canard', 'poele', 'banane', 'bro-charge'] },
  { src: 'monnaies', noms: ['socks', 'punches', 'staples', 'buttons', 'tape', 'teeth'] },
];
const TOLERANCE = 26; // distance RGB max au fond prélevé dans les coins

const browser = await chromium.launch();
const page = await browser.newPage();

for (const p of PLANCHES) {
  const b64 = readFileSync(join(BASE, 'img', `${p.src}.png`)).toString('base64');
  const res = await page.evaluate(async ({ b64, TOLERANCE }) => {
    const img = new Image();
    await new Promise((ok, ko) => { img.onload = ok; img.onerror = ko; img.src = 'data:image/png;base64,' + b64; });
    const W = img.naturalWidth, H = img.naturalHeight;
    const c = document.createElement('canvas'); c.width = W; c.height = H;
    const g = c.getContext('2d'); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, W, H);
    // Couleur de fond : médiane des 4 coins (10x10).
    const echs = [];
    for (const [cx, cy] of [[0, 0], [W - 10, 0], [0, H - 10], [W - 10, H - 10]])
      for (let y = 0; y < 10; y++) for (let x = 0; x < 10; x++) {
        const i = ((cy + y) * W + cx + x) * 4; echs.push([d.data[i], d.data[i + 1], d.data[i + 2]]);
      }
    echs.sort((a, b) => a[0] + a[1] + a[2] - (b[0] + b[1] + b[2]));
    const bg = echs[echs.length >> 1];
    const dist = (i) => { const r = d.data[i] - bg[0], v = d.data[i + 1] - bg[1], b = d.data[i + 2] - bg[2]; return r * r + v * v + b * b; };
    const T2 = TOLERANCE * TOLERANCE;
    // Remplissage depuis les bords : seul le fond CONNECTÉ est retiré (les crèmes à l'intérieur restent).
    const estFond = new Uint8Array(W * H);
    const pile = [];
    for (let x = 0; x < W; x++) { pile.push(x, (H - 1) * W + x); }
    for (let y = 0; y < H; y++) { pile.push(y * W, y * W + W - 1); }
    while (pile.length) {
      const i = pile.pop();
      if (estFond[i] || dist(i * 4) > T2) continue;
      estFond[i] = 1; d.data[i * 4 + 3] = 0;
      const x = i % W, y = (i / W) | 0;
      if (x > 0) pile.push(i - 1); if (x < W - 1) pile.push(i + 1);
      if (y > 0) pile.push(i - W); if (y < H - 1) pile.push(i + W);
    }
    // Composantes connexes des pixels restants (4-connexité, par balayage).
    const vu = new Uint8Array(W * H);
    const comps = [];
    const voisins = [];
    for (let s = 0; s < W * H; s++) {
      if (vu[s] || d.data[s * 4 + 3] === 0) continue;
      let minX = W, minY = H, maxX = 0, maxY = 0, n = 0;
      voisins.length = 0; voisins.push(s); vu[s] = 1;
      while (voisins.length) {
        const i = voisins.pop(); n++;
        const x = i % W, y = (i / W) | 0;
        if (x < minX) minX = x; if (x > maxX) maxX = x;
        if (y < minY) minY = y; if (y > maxY) maxY = y;
        for (const j of [i - 1, i + 1, i - W, i + W]) {
          if (j < 0 || j >= W * H || vu[j] || d.data[j * 4 + 3] === 0) continue;
          const jx = j % W, jy = (j / W) | 0;
          if (Math.abs(jx - x) + Math.abs(jy - y) !== 1) continue;
          vu[j] = 1; voisins.push(j);
        }
      }
      if (n > 800) comps.push({ minX, minY, maxX, maxY, n });
    }
    // Ordre de lecture : regroupe en lignes (recouvrement vertical), puis x croissant.
    comps.sort((a, b) => (a.minY + a.maxY) / 2 - (b.minY + b.maxY) / 2 || a.minX - b.minX);
    const lignes = [];
    for (const cp of comps) {
      const cy = (cp.minY + cp.maxY) / 2;
      const l = lignes.find((L) => Math.abs(L.cy - cy) < (L.h + cp.maxY - cp.minY) / 2);
      if (l) { l.items.push(cp); l.cy = (l.cy * (l.items.length - 1) + cy) / l.items.length; l.h = Math.max(l.h, cp.maxY - cp.minY); }
      else lignes.push({ cy, h: cp.maxY - cp.minY, items: [cp] });
    }
    const tries = lignes.sort((a, b) => a.cy - b.cy).flatMap((l) => l.items.sort((a, b) => a.minX - b.minX));
    // Découpe chaque composante : 4 px de marge, image complète (avec alpha).
    const sorties = [];
    for (const cp of tries) {
      const x = Math.max(0, cp.minX - 4), y = Math.max(0, cp.minY - 4);
      const w = Math.min(W - x, cp.maxX - cp.minX + 8), h = Math.min(H - y, cp.maxY - cp.minY + 8);
      const c2 = document.createElement('canvas'); c2.width = w; c2.height = h;
      c2.getContext('2d').drawImage(c, x, y, w, h, 0, 0, w, h);
      sorties.push({ b64: c2.toDataURL('image/png').split(',')[1], w, h, x, y });
    }
    // L'alpha modifié dans d doit revenir sur le canvas avant tout export.
    g.putImageData(d, 0, 0);
    return { W, H, bg, nbComps: comps.length, sorties, image: c.toDataURL('image/png') };
  }, { b64, TOLERANCE });

  const sous = p.src === 'monnaies' ? 'monnaies' : p.src.split('-')[0];
  mkdirSync(join(BASE, 'img', sous), { recursive: true });
  // Rattache les composantes à leur cellule de grille (centroïde), union des bboxes par cellule :
  // les fragments détachés (étincelles, ombres) restent avec leur icône et l'alpha est gardé.
  const cols = p.noms.length > 6 ? 4 : 3, rows = Math.ceil(p.noms.length / cols);
  const cellules = await page.evaluate(({ sorties, W, H, cols, rows }) => {
    const cellW = W / cols, cellH = H / rows;
    const u = Array.from({ length: rows * cols }, () => null);
    for (const s of sorties) {
      const cx = s.x + s.w / 2, cy = s.y + s.h / 2;
      const k = Math.min(cols - 1, (cx / cellW) | 0) + cols * Math.min(rows - 1, (cy / cellH) | 0);
      if (!u[k]) u[k] = { minX: s.x, minY: s.y, maxX: s.x + s.w, maxY: s.y + s.h };
      else { const b = u[k]; b.minX = Math.min(b.minX, s.x); b.minY = Math.min(b.minY, s.y); b.maxX = Math.max(b.maxX, s.x + s.w); b.maxY = Math.max(b.maxY, s.y + s.h); }
    }
    return u;
  }, { sorties: res.sorties, W: res.W, H: res.H, cols, rows });
  console.log(`${p.src} : ${res.nbComps} composantes → ${cellules.filter(Boolean).length}/${p.noms.length} cellules (fond ${res.bg})`);
  // Recadrage serré de chaque cellule depuis l'image détourée (alpha conservé), +4 px de marge.
  const coupes = await page.evaluate(({ image, cellules }) => {
    return new Promise((ok) => {
      const img = new Image();
      img.onload = () => {
        const out = cellules.map((b) => {
          if (!b) return null;
          const x = Math.max(0, b.minX - 4), y = Math.max(0, b.minY - 4);
          const w = Math.min(img.naturalWidth - x, b.maxX - b.minX + 8), h = Math.min(img.naturalHeight - y, b.maxY - b.minY + 8);
          const c = document.createElement('canvas'); c.width = w; c.height = h;
          c.getContext('2d').drawImage(img, x, y, w, h, 0, 0, w, h);
          return c.toDataURL('image/png').split(',')[1];
        });
        ok(out);
      };
      img.src = image;
    });
  }, { image: res.image, cellules });
  coupes.forEach((b, i) => { if (b && p.noms[i]) writeFileSync(join(BASE, 'img', sous, `${p.noms[i]}.png`), Buffer.from(b, 'base64')); });
}
await browser.close();
