// Boards of ticket #18 (difficulty curve), rendered to PNG with Playwright from the bench and model JSON.
// Principle mockups: nothing visual is retained (the mention is printed on every board).
// Usage: node tools/difficulte/planches.mjs <res-A.json> <res-B.json> <modele.json> <dossier-sortie>
import { chromium } from 'playwright';
import { readFileSync, mkdirSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

const here = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, '$1'));
const root = path.resolve(here, '../..');
const { FIGHTS } = await import(pathToFileURL(path.join(here, 'courbe.ts')).href);
const [, , fA, fB, fM, outDir = 'reports/difficulte'] = process.argv;
const A = JSON.parse(readFileSync(fA, 'utf8'));
const B = JSON.parse(readFileSync(fB, 'utf8'));
const M = JSON.parse(readFileSync(fM, 'utf8'));
mkdirSync(outDir, { recursive: true });

const font = (f) => readFileSync(path.join(root, 'public/fonts', f)).toString('base64');
const CSS = `
@font-face { font-family: Lilita; src: url(data:font/woff2;base64,${font('lilita-one-latin.woff2')}) format('woff2'); }
@font-face { font-family: Nunito; src: url(data:font/woff2;base64,${font('nunito-latin.woff2')}) format('woff2'); font-weight: 200 1000; }
:root { --paper:#f4efe4; --ink:#1d1b18; --ink2:#5a554c; --muted:#8d877b; --grid:#d9d1c1; --band:#e9e1d1; --boss:#e3d6bd;
  --s1:#2a78d6; --s2:#eb6834; --s3:#1baf7a; --hot:#c8321e; }
* { box-sizing: border-box; } body { margin:0; background:var(--paper); color:var(--ink); font-family:Nunito; }
.board { padding:44px 56px 40px; } h1 { font-family:Lilita; font-weight:400; font-size:46px; margin:0 0 6px; letter-spacing:.5px; }
.sub { font-size:19px; color:var(--ink2); margin:0 0 22px; max-width:1400px; line-height:1.35; }
.stamp { display:inline-block; margin:0 0 12px; font:800 14px Nunito; color:var(--hot); border:2px solid var(--hot); padding:5px 10px; transform:rotate(-1deg); text-transform:uppercase; letter-spacing:1px; }
.foot { font-size:14px; color:var(--muted); margin-top:14px; line-height:1.4; }
svg text { font-family:Nunito; } .lbl { font-size:15px; fill:var(--ink2); font-weight:700; } .tick { font-size:14px; fill:var(--muted); font-weight:700; }
.val { font-size:15px; fill:var(--ink); font-weight:800; } .ttl { font-family:Lilita; font-size:24px; fill:var(--ink); }
table { border-collapse:collapse; font-size:16px; } th, td { padding:9px 11px; text-align:left; border-bottom:1.5px solid var(--grid); vertical-align:top; } td { white-space:nowrap; } td.wrap { white-space:normal; }
th { font-weight:900; font-size:14px; color:var(--ink2); text-transform:uppercase; letter-spacing:.6px; } tr.boss td { background:var(--boss); }
.chip { display:inline-block; min-width:24px; padding:2px 7px; margin:0 3px 3px 0; border-radius:12px; border:2px solid var(--ink); font-weight:900; font-size:13px; text-align:center; }
`;
const STAMP = '<div class="stamp">Maquette de principe · rien de visuel n’est retenu</div>';
const PROF = [['faible', 'weak', 'Joueur faible', 'var(--s1)'], ['moyen', 'average', 'Joueur moyen', 'var(--s2)'], ['bon', 'good', 'Bon joueur', 'var(--s3)']];
const TYPE = { sparring: 'Sp', charger: 'C', shooter: 'S', heavy: 'H', lobber: 'L' };
const TYPE_FR = { sparring: 'sparring', charger: 'Charger', shooter: 'Shooter', heavy: 'Heavy', lobber: 'Lobber' };
// Marker shapes per profile (identity never by colour alone): circle, square, triangle.
function marker(k, x, y, fill, r = 7, hollow = false) {
  const st = hollow ? `fill="var(--paper)" stroke="${fill}" stroke-width="2.5"` : `fill="${fill}" stroke="var(--paper)" stroke-width="2"`;
  if (k === 0) return `<circle cx="${x}" cy="${y}" r="${r}" ${st}/>`;
  if (k === 1) return `<rect x="${x - r}" y="${y - r}" width="${2 * r}" height="${2 * r}" rx="2" ${st}/>`;
  return `<path d="M${x} ${y - r * 1.2} L${x + r * 1.1} ${y + r * 0.8} L${x - r * 1.1} ${y + r * 0.8}Z" ${st}/>`;
}

const browser = await chromium.launch();
async function shoot(name, html, w = 1600, h = 1000) {
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body><div class="board" style="position:relative">${STAMP}${html}</div></body></html>`);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(outDir, name), fullPage: true });
  await page.close();
  console.log(path.join(outDir, name));
}

// ---------- shared x axis: 10 fights ----------
const X0 = 120, XW = 1300, colW = XW / 10;
const xOf = (i) => X0 + colW * (i - 0.5);
function fightColumns(top, bottom) {
  let s = '';
  for (const f of FIGHTS) {
    if (f.kind === 'boss') s += `<rect x="${X0 + colW * (f.index - 1)}" y="${top}" width="${colW}" height="${bottom - top}" fill="var(--boss)"/>`;
  }
  s += `<line x1="${X0 + colW * 5}" y1="${top - 10}" x2="${X0 + colW * 5}" y2="${bottom + 70}" stroke="var(--ink)" stroke-width="2" stroke-dasharray="6 6"/>`;
  return s;
}
function fightLabels(y) {
  let s = '';
  for (const f of FIGHTS) {
    const x = xOf(f.index);
    const name = f.kind === 'tutorial' ? 'Tuto' : f.kind === 'boss' ? (f.boss === 'gary' ? 'Gary' : 'Rhonda') : `Bande`;
    s += `<text x="${x}" y="${y}" text-anchor="middle" class="val">${f.index}</text><text x="${x}" y="${y + 20}" text-anchor="middle" class="tick">${name}</text>`;
    const g = f.gang.map((t) => TYPE[t]).join(' ');
    if (g) s += `<text x="${x}" y="${y + 40}" text-anchor="middle" class="tick" style="font-weight:900;fill:var(--ink2)">${g}</text>`;
  }
  s += `<text x="${X0 + colW * 2.5}" y="${y + 66}" text-anchor="middle" class="lbl">Chapitre 1 · gymnase de Millbrook (soirée officielle)</text>`;
  s += `<text x="${X0 + colW * 7.5}" y="${y + 66}" text-anchor="middle" class="lbl">Chapitre 2 · piscine vidée (combat clandestin)</text>`;
  return s;
}

// ---------- Board 1: the six shapes ----------
const SHAPES = [
  ['A', 'Dents de scie', 'Monte dans le chapitre, pic au boss, chute juste après. Le chapitre 2 repart plus haut que le 1.', [-25, 5, 20, 35, 45, 15, 35, 50, 62, 72], 'Recommandée'],
  ['B', 'Paliers façon Punch-Out', 'Les 4 bandes d’un chapitre au même niveau ; seuls le boss et le changement de chapitre montent.', [-25, 20, 20, 20, 45, 35, 35, 35, 35, 72], ''],
  ['C', 'Répit au milieu (salle d’ange d’Archero)', 'Le 3e combat est une bande facile qui rapporte plus : souffle avant la dernière bande et le boss.', [-25, 10, 0, 30, 45, 20, 40, 15, 55, 72], ''],
  ['D', 'Nigel suit ta forme (Smash Classic)', 'Chaque victoire nette monte le combat suivant, chaque défaite le baisse, dans une fourchette par combat. Courbe différente pour chacun.', [-25, 5, 25, 30, 45, 15, 40, 45, 65, 72], 'variable'],
  ['E', 'Le contrat du soir', 'Avant chaque bande, Nigel propose 2 cartes : « booked to lose » (facile, petite paie) ou « main event » (dure, grosse paie). Le joueur choisit sa difficulté.', [-25, 5, 20, 35, 45, 15, 35, 50, 62, 72], 'choix'],
  ['F', 'Bots constants, joueur qui monte', 'Les bandes gardent le même réflexe ; la difficulté baisse d’elle-même avec les armes ramassées et l’arme du boss. Seuls les boss montent.', [-25, 30, 30, 30, 50, 40, 40, 40, 40, 75], ''],
];
function mini(vals, kind) {
  const w = 440, h = 170, x0 = 30, y0 = 10, yw = 130;
  const x = (i) => x0 + (i + 0.5) * ((w - x0 - 10) / 10);
  const y = (v) => y0 + yw - ((v + 25) / 125) * yw;
  let s = `<svg width="${w}" height="${h}">`;
  for (const i of [4, 9]) s += `<rect x="${x(i) - 19}" y="${y0}" width="38" height="${yw}" fill="var(--boss)"/>`;
  s += `<line x1="${x0}" y1="${y0 + yw}" x2="${w - 10}" y2="${y0 + yw}" stroke="var(--grid)" stroke-width="1.5"/>`;
  if (kind === 'variable') {
    const lo = vals.map((v, i) => (i === 0 ? v : v - 15)), hi = vals.map((v, i) => (i === 0 ? v : v + 15));
    s += `<path d="M${hi.map((v, i) => `${x(i)} ${y(v)}`).join(' L')} L${lo.map((v, i) => `${x(9 - i)} ${y(lo[9 - i])}`).join(' L')}Z" fill="var(--s1)" opacity=".18"/>`;
  }
  if (kind === 'choix') {
    const hi = vals.map((v, i) => (FIGHTS[i].kind === 'gang' ? v + 18 : v));
    s += `<polyline points="${hi.map((v, i) => `${x(i)},${y(v)}`).join(' ')}" fill="none" stroke="var(--s2)" stroke-width="2" stroke-dasharray="5 4"/>`;
  }
  s += `<polyline points="${vals.map((v, i) => `${x(i)},${y(v)}`).join(' ')}" fill="none" stroke="var(--ink)" stroke-width="2.5"/>`;
  vals.forEach((v, i) => { s += `<circle cx="${x(i)}" cy="${y(v)}" r="${FIGHTS[i].kind === 'boss' ? 7 : 5}" fill="${FIGHTS[i].kind === 'boss' ? 'var(--hot)' : 'var(--ink)'}" stroke="var(--paper)" stroke-width="2"/>`; });
  for (let i = 0; i < 10; i++) s += `<text x="${x(i)}" y="${h - 8}" text-anchor="middle" class="tick" style="font-size:12px">${i + 1}</text>`;
  return s + '</svg>';
}
await shoot('planche-1-formes.png', `
<h1>6 formes possibles pour les 10 combats</h1>
<p class="sub">Hauteur = difficulté ressentie au combat (part d’échecs au 1er essai). Bandes ocre = boss. Ce sont des formes à comparer, pas des réglages : les chiffres de la forme A sont sur les planches 2 et 3.</p>
<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:22px 28px">
${SHAPES.map(([k, n, d, v, tag]) => `<div style="border:2px solid var(--ink);border-radius:14px;padding:16px 18px;background:#fbf8f1">
<div style="display:flex;align-items:baseline;gap:10px"><span style="font:400 34px Lilita">${k}</span><span style="font:900 21px Nunito">${n}</span>${tag === 'Recommandée' ? '<span style="margin-left:auto;font:900 13px Nunito;color:var(--hot);text-transform:uppercase">ma reco</span>' : ''}</div>
${mini(v, tag)}<div style="font-size:16px;line-height:1.35;color:var(--ink2)">${d}</div></div>`).join('')}
</div>
<p class="foot">D : la zone bleue = la fourchette où Nigel peut placer le combat selon ta forme. E : pointillés orange = la carte « main event » si on la prend. Références : Punch-Out!! (B), Archero, salle d’ange (C), Smash Ultimate Classic, intensité (D), Hades, pacte de châtiment (E), Brawl Stars, Robo Rumble (F, inverse). Sources dans reports/difficulte/references.md.</p>`, 1600, 1000);

// ---------- Board 2: curve A, intensity + estimated first-try win rate ----------
const Y = (v, top, h) => top + h - ((v + 25) / 125) * h;
let s2 = `<svg width="1520" height="935">`;
// Panel 1: the sawtooth = share of first attempts LOST by the average player (target), with the bot reflexes below.
const t1 = 40, h1 = 270;
const Yl = (p) => t1 + h1 - (p / 0.6) * h1;
s2 += `<text x="${X0}" y="24" class="ttl">Dents de scie : part d’échecs visée au 1er essai (joueur moyen)</text>` + fightColumns(t1, t1 + h1);
for (const p of [0, 0.2, 0.4, 0.6]) s2 += `<line x1="${X0}" x2="${X0 + XW}" y1="${Yl(p)}" y2="${Yl(p)}" stroke="var(--grid)"/><text x="${X0 - 12}" y="${Yl(p) + 5}" text-anchor="end" class="tick">${Math.round(p * 100)} %</text>`;
s2 += `<polyline points="${FIGHTS.map((f) => `${xOf(f.index)},${Yl(1 - f.target.average)}`).join(' ')}" fill="none" stroke="var(--ink)" stroke-width="2.5"/>`;
for (const f of FIGHTS) {
  const y = Yl(1 - f.target.average);
  s2 += `<circle cx="${xOf(f.index)}" cy="${y}" r="${f.kind === 'boss' ? 9 : 6}" fill="${f.kind === 'boss' ? 'var(--hot)' : 'var(--ink)'}" stroke="var(--paper)" stroke-width="2"/>`;
  s2 += `<text x="${xOf(f.index)}" y="${y - 16}" text-anchor="middle" class="val">${Math.round((1 - f.target.average) * 100)} %</text>`;
  s2 += `<text x="${xOf(f.index)}" y="${t1 + h1 + 26}" text-anchor="middle" class="tick">réflexes ${f.intensity}</text>`;
}
s2 += `<text x="${xOf(6) + 16}" y="${Yl(0) - 8}" class="lbl" style="fill:var(--hot)">← chute juste après le boss</text>`;
// Panel 2: win rate
const t2 = 420, h2 = 340;
const Yp = (p) => t2 + h2 - p * h2;
s2 += `<text x="${X0}" y="${t2 - 22}" class="ttl">Victoire au 1er essai : cible (creux) et estimation (plein)</text>` + fightColumns(t2, t2 + h2);
for (const p of [0, 0.25, 0.5, 0.75, 1]) s2 += `<line x1="${X0}" x2="${X0 + XW}" y1="${Yp(p)}" y2="${Yp(p)}" stroke="var(--grid)"/><text x="${X0 - 12}" y="${Yp(p) + 5}" text-anchor="end" class="tick">${Math.round(p * 100)} %</text>`;
for (const f of M.fights) {
  PROF.forEach(([h, en, , col], k) => {
    const x = xOf(f.index) + (k - 1) * 30;
    const tv = f.target[en], e = f.est[h];
    if (e?.win != null) {
      s2 += `<line x1="${x}" x2="${x}" y1="${Yp(tv)}" y2="${Yp(e.win)}" stroke="${col}" stroke-width="2" opacity=".55"/>`;
      s2 += marker(k, x, Yp(e.win), col, 7);
    }
    s2 += marker(k, x, Yp(tv), col, 7, true);
  });
  const src = f.est.moyen?.source;
  s2 += `<text x="${xOf(f.index)}" y="${t2 + h2 + 22}" text-anchor="middle" class="tick" style="font-size:12px;font-style:italic">${src === 'measured' ? 'mesuré' : src === 'proxy' ? 'substitut' : 'modèle'}</text>`;
}
s2 += fightLabels(t2 + h2 + 50);
// legend
let lx = X0;
PROF.forEach(([, , n, col], k) => { s2 += marker(k, lx + 8, 915, col, 7) + `<text x="${lx + 24}" y="920" class="lbl">${n}</text>`; lx += 190; });
s2 += marker(1, lx + 8, 915, 'var(--ink2)', 7, true) + `<text x="${lx + 24}" y="920" class="lbl">creux = cible</text>`;
s2 += '</svg>';
await shoot('planche-2-courbe-A.png', `<h1>Courbe A · dents de scie : ce qu’on vise et ce qu’on estime</h1>
<p class="sub">Tranché le 2026-10-28 ; joueur à 3 barres (2 relevés). En haut, la difficulté visée, calée sur Royal Match (≈ 80 / 60 / 40 % au 1er essai pour un niveau normal / dur / très dur, plus de 90 % sur les premiers niveaux) ; sous chaque combat, les réflexes des bots (−25 Tuto, 0 Facile, 35 Moyen). En bas : combat 1 <b>mesuré</b> en vrai duel ; bandes = <b>modèle</b> bâti sur 210 duels mesurés ; boss = <b>substitut</b> (duel contre un bot générique à 300 PV, pas Gary ni Rhonda). C Charger, S Shooter, H Heavy, L Lobber.</p>${s2}`, 1600, 1250);

// ---------- Board 3: the table of 10 fights ----------
// Before the 3-bar decision (player at 2 bars): reflex intensities and first-try targets (weak, average, good).
const DRAFT = { 1: -25, 2: 5, 3: -10, 4: 10, 5: 40, 6: 5, 7: -5, 8: 20, 9: 25, 10: 48 };
const OLD_T = { 1: [0.95, 1, 1], 2: [0.85, 0.95, 1], 3: [0.75, 0.9, 1], 4: [0.6, 0.8, 0.95], 5: [0.35, 0.6, 0.9], 6: [0.85, 0.95, 1], 7: [0.65, 0.85, 1], 8: [0.5, 0.75, 0.95], 9: [0.4, 0.65, 0.9], 10: [0.2, 0.45, 0.8] };
const NOTE_FR = {
  1: 'Un seul adversaire, combat imperdable ; les boutons arrivent un par un (#19) ; l’entrée de la bande clôt le combat.',
  2: 'Première bande ; un seul attaquant à la fois ; toucher pour cibler appris ici (#19).',
  3: 'Le Heavy arrive (un nouveau type = petite marche seulement).',
  4: 'Bande la plus dure du chapitre 1 : le Heavy protège deux Shooters.',
  5: 'Gary the Muskrat, 2 phases ; lâche le T-Shirt Cannon, qu’on garde.',
  6: 'Chute après le boss ; nouvelle arène ; le Lobber arrive sur un combat facile.',
  7: 'Premier duo Heavy + Lobber.',
  8: 'Deux tireurs de loin derrière un bouclier.',
  9: 'Bande la plus dure de la v1 (3 bots, tranché).',
  10: 'Rink Rat Rhonda, 2 phases ; lâche le Roller Skate.',
};
const pct = (v) => (v == null ? '—' : `${Math.round(v * 100)} %`);
const rows = FIGHTS.map((f) => {
  const m = M.fights.find((x) => x.index === f.index);
  const e = m.est.moyen;
  const dur = e?.medS != null ? `${Math.round(e.medS)} s (p90 ${Math.round(e.p90S)})` : '—';
  const gang = f.kind === 'boss' ? `<b>${f.boss === 'gary' ? 'Gary the Muskrat' : 'Rink Rat Rhonda'}</b>, 2 phases` : f.gang.map((t) => `<span class="chip">${TYPE[t]}</span>`).join('') + `<div style="font-size:13px;color:var(--muted)">${f.gang.map((t) => TYPE_FR[t]).join(' · ')}</div>`;
  return `<tr class="${f.kind === 'boss' ? 'boss' : ''}"><td><b style="font:400 24px Lilita">${f.index}</b></td><td>${f.kind === 'tutorial' ? 'Tuto' : f.kind === 'boss' ? 'Boss' : 'Bande'}</td><td class="wrap">${gang}</td><td>${DRAFT[f.index] != null && DRAFT[f.index] !== f.intensity ? `<span style="color:var(--muted);text-decoration:line-through">${DRAFT[f.index]}</span> → ` : ''}<b>${f.intensity}</b></td><td>${f.attackTokens}</td><td>${f.telegraphS.toFixed(2).replace('.', ',')} s</td><td>${f.enrageS ?? '—'}${f.enrageS ? ' s' : ''}</td><td>${f.botDamageMult === 1 ? '×1' : `×${String(f.botDamageMult).replace('.', ',')}`}</td><td>${f.kind === 'boss' ? 'arme du boss' : f.dropRarity}</td><td>${pct(f.target.weak)} / ${pct(f.target.average)} / ${pct(f.target.good)}${(() => { const o = OLD_T[f.index]; const now = [f.target.weak, f.target.average, f.target.good]; return o.some((v, k) => Math.abs(v - now[k]) > 1e-9) ? `<div style="font-size:13px;color:var(--muted)">avant : <span style="text-decoration:line-through">${o.map((v) => Math.round(v * 100)).join(' / ')} %</span></div>` : ''; })()}</td><td>${pct(m.est.faible.win)} / ${pct(m.est.moyen.win)} / ${pct(m.est.bon.win)}</td><td>${dur}</td><td class="wrap" style="font-size:14px;color:var(--ink2);max-width:320px">${NOTE_FR[f.index]}</td></tr>`;
}).join('');
await shoot('planche-3-tableau.png', `<h1>Les 10 combats de la courbe A, levier par levier</h1>
<p class="sub">Tranché le 2026-10-28 (délégation d’Adem). Combat 1 imperdable : l’entrée de la bande le clôt. Victoires : faible / moyen / bon. Durée = joueur moyen, combats gagnés (médiane, et 90 % des combats en dessous). PV fixes par type : Charger 60, Shooter 45, Heavy 120 (bouclier de face), Lobber 55 ; joueur 100 PV × 3 barres (2 relevés).</p>
<table><tr><th>#</th><th>Type</th><th>Adversaires</th><th>Réflexes<br>(2 barres → 3)</th><th>Attaquants max</th><th>Signal</th><th>Enrage</th><th>Dégâts bots</th><th>Arme lâchée max</th><th>Cible 1er essai<br>(faible / moyen / bon)</th><th>Estimé</th><th>Durée estimée</th><th>Rôle</th></tr>${rows}</table>
<p class="foot">Attaquants max = jeton d’attaque de R9 (2 au plus). Signal = durée de la ligne rouge ou du cercle avant une attaque (0,4 s minimum, fiche #14). Aide silencieuse après défaites (tranchée, le joueur n’est pas prévenu) : à partir de la 2e défaite d’affilée sur un combat, −8 d’intensité par défaite, −24 au plus, jamais sous le niveau Tuto.</p>`, 1900, 1100);

// ---------- Board 4: the duel bench ----------
const prof = (r) => r.humain;
function cellStats(rs) { const w = rs.filter((r) => r.winner === 0); const t = w.map((r) => r.fightTime).sort((a, b) => a - b); return { n: rs.length, win: w.length / Math.max(1, rs.length), med: t[Math.floor(t.length / 2)] ?? null, p90: t[Math.min(t.length - 1, Math.floor(t.length * 0.9))] ?? null, max: t[t.length - 1] ?? null }; }
const Is = [...new Set(B.filter((r) => r.id.startsWith('B-I')).map((r) => r.I))].sort((a, b) => a - b);
const PW = 620, PH = 330, px0 = 80;
const xI = (I) => px0 + ((I + 25) / 125) * (PW - px0 - 20);
function panel(title, getY, yMax, ticks, fmt, offX) {
  let s = `<g transform="translate(${offX},0)"><text x="${px0}" y="26" class="ttl">${title}</text>`;
  const yy = (v) => 50 + PH - (v / yMax) * PH;
  for (const t of ticks) s += `<line x1="${px0}" x2="${PW - 20}" y1="${yy(t)}" y2="${yy(t)}" stroke="var(--grid)"/><text x="${px0 - 10}" y="${yy(t) + 5}" text-anchor="end" class="tick">${fmt(t)}</text>`;
  for (const [v, n] of [[-25, 'Tuto'], [0, 'Facile'], [35, 'Moyen'], [70, 'Difficile'], [100, 'Hardc.']]) s += `<text x="${xI(v)}" y="${PH + 76}" text-anchor="middle" class="tick">${n}</text>`;
  s += `<text x="${(px0 + PW) / 2}" y="${PH + 100}" text-anchor="middle" class="lbl">intensité du bot</text>`;
  PROF.forEach(([h, , n, col], k) => {
    const pts = Is.map((I) => { const c = cellStats(B.filter((r) => r.id === `B-I${I}-${h}`)); return [I, c.n ? getY(c) : null]; }).filter(([, v]) => v != null);
    s += `<polyline points="${pts.map(([I, v]) => `${xI(I)},${yy(v)}`).join(' ')}" fill="none" stroke="${col}" stroke-width="2"/>`;
    for (const [I, v] of pts) s += marker(k, xI(I), yy(v), col, 6);
    s += marker(k, px0 + 10 + k * 150, PH + 128, col, 6) + `<text x="${px0 + 24 + k * 150}" y="${PH + 133}" class="lbl">${n}</text>`;
  });
  return s + '</g>';
}
let s4 = `<svg width="1500" height="${PH + 150}">`;
s4 += panel('Victoires du joueur en duel', (c) => c.win, 1, [0, 0.25, 0.5, 0.75, 1], (t) => `${Math.round(t * 100)} %`, 0);
s4 += panel('Durée médiane d’un duel gagné', (c) => c.med, 80, [0, 20, 40, 60, 80], (t) => `${t} s`, 760);
s4 += '</svg>';
const tuto = PROF.map(([h, , label]) => ({ label, ...cellStats(B.filter((r) => r.id === `TUTO-${h}`)) }));
const grid = ['easy', 'medium', 'hard', 'hardcore'].map((lv) => `<tr><td><b>${{ easy: 'Facile', medium: 'Moyen', hard: 'Difficile', hardcore: 'Hardcore' }[lv]}</b></td>${PROF.map(([h]) => { const c = cellStats(A.filter((r) => r.id === `G-${h}-${lv}`)); return `<td>${pct(c.win)} · ${c.med != null ? Math.round(c.med) + ' s' : '—'} <span style="color:var(--muted)">(n=${c.n})</span></td>`; }).join('')}</tr>`).join('');
const first = A.filter((r) => r.id.startsWith('T-'));
const firstRows = ['faible', 'moyen'].map((h) => `<tr><td><b>${h}</b></td>${[40, 60, 100].map((hp) => { const c = cellStats(first.filter((r) => r.id === `T-${h}-hp${hp}`)); return `<td>${pct(c.win)} · méd. ${c.med != null ? Math.round(c.med) : '—'} s · max ${c.max != null ? Math.round(c.max) : '—'} s</td>`; }).join('')}</tr>`).join('');
await shoot('planche-4-banc-duel.png', `<h1>Ce que le banc a mesuré (duels 1 contre 1)</h1>
<p class="sub">Duels joués en vrai dans le moteur (règle de K.O. de la fiche #32 : barre de vie, sonnage), sans rendu, ${B.length} matchs à 3 barres (+ ${A.length} du 1er banc à 2 barres). P1 = humain simulé (faible / moyen / bon), P2 = le bot actuel réglé à l’intensité donnée. Bot : 100 PV, 1 barre ; joueur : 100 PV, 3 barres (2 relevés). Arène : Archipel (les arènes de la v1 ne sont pas encore dans le moteur).</p>
${s4}
<div style="display:grid;grid-template-columns:1.1fr 1fr;gap:40px;margin-top:6px">
<div><div style="font:400 24px Lilita;margin-bottom:8px">Combat 1 réglé comme la courbe (Tuto, bot 60 PV)</div>
<table><tr><th>Joueur</th><th>Victoires</th><th>Médiane</th><th>90 % sous</th><th>Le plus long</th></tr>${tuto.map((c) => `<tr><td><b>${c.label}</b></td><td>${pct(c.win)} (n=${c.n})</td><td>${c.med != null ? Math.round(c.med) + ' s' : '—'}</td><td>${c.p90 != null ? Math.round(c.p90) + ' s' : '—'}</td><td>${c.max != null ? Math.round(c.max) + ' s' : '—'}</td></tr>`).join('')}</table>
<div style="font:400 24px Lilita;margin:18px 0 8px">Bot Facile, PV du bot 40 / 60 / 100 <span style="font:700 15px Nunito;color:var(--muted)">(1er banc, joueur à 2 barres)</span></div>
<table><tr><th>Joueur</th><th>40 PV</th><th>60 PV</th><th>100 PV</th></tr>${firstRows}</table></div>
<div><div style="font:400 24px Lilita;margin-bottom:8px">Les 4 niveaux actuels du bot (victoires · durée médiane) <span style="font:700 15px Nunito;color:var(--muted)">(1er banc, 2 barres)</span></div>
<table><tr><th>Bot</th><th>Faible</th><th>Moyen</th><th>Bon</th></tr>${grid}</table>
<p class="foot" style="margin-top:12px">Ce que le banc ne mesure pas : une bande de 3 bots, les types Charger / Shooter / Heavy / Lobber (le bot actuel est générique), les boss, le tutoriel avec ses boutons qui arrivent un par un, un vrai pouce sur un écran tactile, les arènes de la v1. Durées en temps de jeu. Avec 8 à 10 matchs par case, un écart de moins de 20 points entre deux cases n’est pas significatif. Substitut de boss (bot générique à 300 PV), joueur moyen : ${['30','45','55','72'].map((I) => { const c = cellStats(B.filter((r) => r.id === `BOSS-I${I}-moyen`)); return `${pct(c.win)} à ${I}`; }).join(', ')} (n = 6 à 8).</p></div></div>`, 1600, 1250);

await browser.close();
