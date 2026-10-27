// Silhouettes de principe des boss (fiche #16), dessinées en SVG dans le style du rendu du gymnase
// (aplats, contour épais, tête ronde). Tout est à l'échelle : le héros fait 85 unités de haut.
// RIEN DE VISUEL N'EST RETENU : ce sont des maquettes pour juger la silhouette et l'échelle.
export const O = '#2B1D14';
const SW = 4;
const SK = '#FFD0A1';
const A = (base, extra = '') => {
  const o = { ...base };
  for (const m of extra.matchAll(/([\w-]+)="([^"]*)"/g)) o[m[1]] = m[2];
  return Object.entries(o).map(([k, v]) => `${k}="${v}"`).join(' ');
};
const ST = { stroke: O, 'stroke-width': SW, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };
const st = A(ST);
const rect = (x, y, w, h, r, f, extra = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" ${A({ fill: f, ...ST }, extra)}/>`;
const circ = (cx, cy, r, f, extra = '') => `<circle cx="${cx}" cy="${cy}" r="${r}" ${A({ fill: f, ...ST }, extra)}/>`;
const ell = (cx, cy, rx, ry, f, extra = '') => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" ${A({ fill: f, ...ST }, extra)}/>`;
const path = (d, f, extra = '') => `<path d="${d}" ${A({ fill: f || 'none', ...ST }, extra)}/>`;
const line = (d, extra = '') => `<path d="${d}" ${A({ fill: 'none', ...ST }, extra)}/>`;
const eyes = (cx, cy, gap = 9, r = 3.2) => `<circle cx="${cx - gap}" cy="${cy}" r="${r}" fill="${O}"/><circle cx="${cx + gap}" cy="${cy}" r="${r}" fill="${O}"/>`;
const mouth = (cx, cy, w = 7, open = false) => open
  ? `<path d="M${cx - w} ${cy} Q${cx} ${cy + w * 1.6} ${cx + w} ${cy} Z" fill="#7A2A1E" ${st} stroke-width="3"/>`
  : `<path d="M${cx - w} ${cy} Q${cx} ${cy + w * 0.7} ${cx + w} ${cy}" fill="none" ${st} stroke-width="3"/>`;
const brows = (cx, cy, gap = 9, angry = true) => angry
  ? `<path d="M${cx - gap - 6} ${cy - 3} L${cx - gap + 5} ${cy + 2} M${cx + gap + 6} ${cy - 3} L${cx + gap - 5} ${cy + 2}" ${st} stroke-width="3.5"/>`
  : '';

// Le héros (échelle de référence) : 85 unités, pieds sur y = base.
export function bro(x, base = 285, f = '#E8503A') {
  const y = base - 85;
  return `<g>${rect(x - 12, base - 16, 11, 16, 4, '#3B2A20')}${rect(x + 1, base - 16, 11, 16, 4, '#3B2A20')}
  ${rect(x - 20, y + 22, 40, 46, 10, f)}${rect(x - 29, y + 26, 10, 26, 5, f)}${rect(x + 19, y + 26, 10, 26, 5, f)}
  ${circ(x, y + 20, 24, SK)}${eyes(x, y + 20, 8, 2.8)}${mouth(x, y + 30, 5)}</g>`;
}

const persos = {};

// ---------- CHAPITRE 1 · gymnase de Millbrook ----------
persos.bill = () => `
  <g>
  <!-- tourbillon -->
  <path d="M30 130 Q120 60 205 120" fill="none" stroke="#8FB4E8" stroke-width="5" stroke-dasharray="3 10" stroke-linecap="round"/>
  <path d="M20 190 Q120 245 215 175" fill="none" stroke="#8FB4E8" stroke-width="5" stroke-dasharray="3 10" stroke-linecap="round"/>
  ${rect(86, 255, 28, 30, 8, '#1F1A17')}${rect(126, 255, 28, 30, 8, '#1F1A17')}
  ${rect(84, 236, 30, 30, 8, '#2E4E99')}${rect(126, 236, 30, 30, 8, '#2E4E99')}
  ${rect(66, 160, 108, 92, 28, '#3F6FD1')}
  ${rect(66, 226, 108, 18, 4, '#F2C230')}${circ(120, 235, 14, '#C9CED6')}${circ(120, 235, 6, '#8E96A3')}
  ${rect(40, 168, 30, 66, 15, '#3F6FD1')}${rect(170, 168, 30, 66, 15, '#3F6FD1')}
  ${circ(53, 244, 17, SK)}${circ(187, 244, 17, SK)}
  ${circ(120, 126, 34, SK)}
  ${path('M89 108 Q120 80 151 108 L151 114 Q120 96 89 114 Z', '#D2402F')}
  ${brows(120, 124, 12)}${eyes(120, 129, 12, 3.4)}
  ${path('M98 142 Q120 134 142 142 Q132 156 120 150 Q108 156 98 142 Z', '#4A2E1B')}
  </g>`;

persos.maximilian = () => `
  <g>
  ${rect(86, 266, 24, 19, 6, '#1F1A17')}${rect(128, 266, 24, 19, 6, '#1F1A17')}
  ${path('M70 126 Q120 108 170 126 L178 270 Q120 280 62 270 Z', '#9B7447')}
  ${path('M120 126 L120 272', '', 'fill="none"')}
  ${circ(126, 160, 4, '#5B4128')}${circ(126, 190, 4, '#5B4128')}${circ(126, 220, 4, '#5B4128')}
  ${rect(70, 214, 100, 12, 3, '#6E5232')}
  ${ell(66, 190, 14, 18, '#9B7447')}
  ${rect(46, 150, 24, 78, 12, '#9B7447')}${circ(58, 234, 12, SK)}
  ${rect(170, 150, 24, 44, 12, '#9B7447')}${circ(182, 200, 12, SK)}
  ${path('M92 118 L120 150 L148 118 L158 100 L82 100 Z', '#7D5B36')}
  ${circ(120, 84, 27, SK)}
  ${rect(94, 78, 52, 14, 5, '#1F1A17')}${path('M94 80 L146 80', '', 'stroke="#fff" stroke-opacity="0.5" stroke-width="2" fill="none"')}
  ${mouth(120, 104, 6)}
  ${ell(120, 62, 44, 9, '#3A3A44')}${rect(92, 22, 56, 42, 12, '#3A3A44')}${rect(92, 50, 56, 9, 2, '#C9A227')}
  </g>`;

persos.gary = () => `
  <g>
  ${path('M158 268 Q214 270 224 232 Q232 262 214 286 Q186 296 156 282 Z', '#4A3320')}
  ${rect(88, 262, 28, 23, 10, '#7A5030')}${rect(126, 262, 28, 23, 10, '#7A5030')}
  ${rect(78, 190, 84, 78, 18, '#2F6FE0')}${circ(120, 232, 15, '#F2C230')}
  <text x="120" y="239" text-anchor="middle" font-family="Lilita One" font-size="20" fill="${O}">M</text>
  ${rect(56, 196, 26, 62, 13, '#9A6B43')}${rect(158, 196, 26, 62, 13, '#9A6B43')}
  ${circ(70, 262, 13, '#7A5030')}${circ(170, 262, 13, '#7A5030')}
  ${circ(84, 84, 14, '#9A6B43')}${circ(84, 84, 7, '#D9A47A')}
  ${circ(156, 84, 14, '#9A6B43')}${circ(156, 84, 7, '#D9A47A')}
  ${circ(120, 128, 66, '#9A6B43')}
  ${ell(120, 152, 38, 30, '#E8C9A5')}
  ${circ(96, 108, 17, '#fff')}${circ(144, 108, 17, '#fff')}
  ${circ(99, 111, 6, O)}${circ(140, 106, 6, O)}
  ${ell(120, 136, 12, 8, O)}
  ${rect(108, 148, 11, 18, 3, '#fff', 'stroke-width="3"')}${rect(121, 148, 11, 18, 3, '#fff', 'stroke-width="3"')}
  <!-- tête de Gary (phase 2) -->
  <g transform="translate(196 118) scale(.62)">
    ${circ(0, 0, 30, SK)}${eyes(0, -3, 10, 3.4)}${brows(0, -5, 10)}
    ${path('M-14 14 Q0 8 14 14 Q8 22 0 19 Q-8 22 -14 14 Z', '#3A2A1E')}
    <path d="M30 -20 q8 8 4 16 q-8 -4 -4 -16" fill="#8FD0F5" ${st} stroke-width="3"/>
  </g>
  </g>`;

persos.coach = () => `
  <g>
  ${rect(104, 226, 14, 59, 5, '#1F1A17')}${rect(122, 226, 14, 59, 5, '#1F1A17')}
  ${rect(100, 196, 20, 40, 5, '#E9E3D3')}${rect(120, 196, 20, 40, 5, '#E9E3D3')}
  ${rect(86, 132, 68, 74, 14, '#D2402F')}${rect(116, 132, 8, 74, 0, '#fff', 'stroke="none"')}
  ${rect(66, 136, 22, 56, 11, '#D2402F')}${circ(77, 198, 12, SK)}
  ${rect(152, 118, 22, 52, 11, '#D2402F')}${circ(166, 112, 12, SK)}
  ${circ(166, 80, 20, '#F08A2D')}${line('M146 80 Q166 70 186 80 M166 60 Q158 80 166 100')}
  ${rect(46, 182, 34, 42, 4, '#B98A4B')}${rect(54, 178, 18, 8, 3, '#8E96A3')}
  ${circ(120, 106, 24, SK)}
  ${path('M96 98 Q120 78 144 98 L152 102 L90 102 Z', '#F4F1EA')}
  ${eyes(120, 108, 8, 3)}${brows(120, 106, 8)}
  ${circ(120, 120, 6, '#F2C230')}
  ${line('M120 126 Q122 142 120 150', 'stroke="#F2C230"')}
  </g>`;

persos.marshal = () => `
  <g>
  ${rect(88, 258, 26, 27, 8, '#1F1A17')}${rect(126, 258, 26, 27, 8, '#1F1A17')}
  ${rect(78, 168, 84, 96, 22, '#C9A227')}
  ${rect(78, 205, 84, 10, 2, '#E6EAF0')}${rect(78, 232, 84, 10, 2, '#E6EAF0')}
  ${rect(48, 176, 30, 62, 15, '#C9A227')}${circ(63, 246, 15, '#1F1A17')}
  ${rect(162, 176, 30, 62, 15, '#C9A227')}${circ(177, 246, 15, '#1F1A17')}
  ${rect(168, 150, 28, 70, 10, '#D2402F')}${rect(172, 140, 20, 14, 4, '#1F1A17')}
  ${line('M192 150 Q220 150 218 190 Q214 230 192 238', 'stroke-width="6" stroke="#1F1A17"')}
  ${circ(120, 138, 30, SK)}
  ${path('M86 132 Q120 80 154 132 L162 140 L78 140 Z', '#D2402F')}
  ${circ(120, 110, 9, '#F2C230')}
  ${eyes(120, 140, 11, 3.2)}${brows(120, 138, 11)}
  ${path('M102 154 Q120 146 138 154 Q130 164 120 160 Q110 164 102 154 Z', '#4A2E1B')}
  </g>`;

// ---------- CHAPITRE 2 · combat clandestin ----------
persos.keelhaul = () => `
  <g>
  ${path('M70 130 L170 130 L196 270 L44 270 Z', '#F4F1EA')}
  <g opacity=".9">${[0, 1, 2, 3, 4, 5].map((i) => `<rect x="${52 + i * 22}" y="${150 + (i % 2) * 22}" width="22" height="22" fill="#D2402F" stroke="none"/>`).join('')}</g>
  ${rect(88, 258, 26, 27, 8, '#1F1A17')}${rect(126, 258, 26, 27, 8, '#1F1A17')}
  ${rect(84, 214, 32, 52, 6, '#2E3A5E')}${rect(124, 214, 32, 52, 6, '#2E3A5E')}
  ${rect(84, 150, 72, 72, 14, '#F4F1EA')}
  ${[0, 1, 2, 3].map((i) => `<rect x="84" y="${160 + i * 16}" width="72" height="8" fill="#D2402F" stroke="none"/>`).join('')}
  ${rect(84, 204, 72, 12, 3, '#C9A227')}
  ${rect(56, 156, 28, 56, 14, '#F4F1EA')}${circ(70, 216, 13, SK)}
  ${rect(156, 156, 28, 56, 14, '#F4F1EA')}${circ(170, 216, 13, SK)}
  ${rect(176, 110, 14, 120, 6, '#E8C9A5')}${rect(170, 96, 26, 24, 8, '#3F6FD1')}
  ${circ(120, 126, 26, SK)}
  ${path('M94 124 Q120 150 146 124 Q140 160 120 158 Q100 160 94 124 Z', '#2A2321')}
  ${circ(110, 120, 8, '#1F1A17')}${line('M96 112 L130 98', 'stroke-width="3"')}
  ${circ(132, 120, 3.2, O)}
  ${path('M86 106 Q120 70 154 106 Q120 98 86 106 Z', '#1F1A17')}
  ${path('M96 100 L120 76 L144 100 Z', '#2A2321')}
  ${circ(120, 94, 5, '#fff', 'stroke-width="2.5"')}
  </g>`;

persos.dave = () => `
  <g>
  ${rect(104, 100, 12, 56, 5, '#8B6B4A')}
  ${circ(120, 126, 28, '#F4F1EA')}
  ${path('M92 124 Q120 76 148 124 Z', '#F4F1EA')}
  ${rect(100, 114, 40, 14, 6, '#2B2B33')}
  ${rect(48, 168, 144, 18, 6, '#6E5232')}${rect(60, 158, 120, 12, 4, '#8E96A3')}
  ${rect(48, 180, 144, 78, 22, '#2FA39A')}
  ${rect(56, 204, 128, 20, 4, '#8B6B4A')}
  ${rect(78, 226, 84, 26, 6, '#2B2B33')}${[0, 1, 2, 3, 4].map((i) => `<line x1="${88 + i * 16}" y1="228" x2="${88 + i * 16}" y2="250" stroke="#8E96A3" stroke-width="3"/>`).join('')}
  ${circ(70, 196, 13, '#F8E27A')}${circ(170, 196, 13, '#F8E27A')}${circ(70, 196, 5, '#fff', 'stroke="none"')}${circ(170, 196, 5, '#fff', 'stroke="none"')}
  ${rect(56, 252, 128, 14, 5, '#C9CED6')}
  ${circ(80, 268, 18, '#1F1A17')}${circ(80, 268, 8, '#C9CED6')}
  ${circ(160, 268, 18, '#1F1A17')}${circ(160, 268, 8, '#C9CED6')}
  ${rect(40, 150, 20, 40, 10, '#F4F1EA')}${rect(180, 150, 20, 40, 10, '#F4F1EA')}
  <text x="120" y="219" text-anchor="middle" font-family="Lilita One" font-size="22" fill="#F4F1EA" stroke="${O}" stroke-width="1">7</text>
  </g>`;

persos.dot = () => `
  <g>
  ${rect(88, 256, 28, 29, 8, '#1F1A17')}${rect(124, 256, 28, 29, 8, '#1F1A17')}
  ${rect(88, 214, 26, 48, 6, '#E07A2F')}${rect(126, 214, 26, 48, 6, '#E07A2F')}
  ${rect(82, 160, 76, 62, 16, '#E07A2F')}${rect(98, 176, 44, 30, 6, '#C9631E')}
  ${rect(58, 166, 26, 54, 13, '#E07A2F')}${circ(70, 226, 15, '#5B4B3E')}
  ${rect(156, 150, 26, 54, 13, '#E07A2F')}${circ(170, 144, 15, '#5B4B3E')}
  ${line('M170 144 Q200 90 190 56', 'stroke-width="5" stroke="#8E96A3"')}
  ${path('M170 44 L170 20 Q170 -2 192 -2 Q214 -2 214 20 L214 44 L198 44 L198 22 Q198 14 192 14 Q186 14 186 22 L186 44 Z', '#D2402F')}
  ${rect(168, 40, 18, 12, 2, '#C9CED6')}${rect(198, 40, 18, 12, 2, '#C9CED6')}
  <path d="M154 20 l8 14 M232 22 l-10 12 M192 -16 l0 -10" stroke="#F8E27A" stroke-width="4" stroke-linecap="round"/>
  ${circ(120, 134, 26, '#6B6F78')}
  ${path('M94 128 Q120 100 146 128 L146 150 Q120 160 94 150 Z', '#3A3E46')}
  ${rect(102, 126, 36, 12, 4, '#8FD0F5')}
  </g>`;

persos.deputy = () => `
  <g>
  ${rect(88, 258, 26, 27, 8, '#1F1A17')}${rect(126, 258, 26, 27, 8, '#1F1A17')}
  ${rect(88, 214, 26, 48, 6, '#4A4F3A')}${rect(126, 214, 26, 48, 6, '#4A4F3A')}
  ${rect(82, 148, 76, 74, 16, '#B49B6A')}
  ${rect(82, 204, 76, 12, 3, '#1F1A17')}${circ(120, 210, 6, '#F2C230')}
  ${path('M70 168 L80 160 L90 168 L84 178 Z', '#F2C230')}
  ${rect(56, 154, 28, 56, 14, '#B49B6A')}${circ(70, 214, 13, SK)}
  ${rect(156, 150, 28, 52, 14, '#B49B6A')}${circ(170, 148, 13, SK)}
  ${rect(168, 118, 40, 24, 6, '#6B6F78')}${circ(200, 130, 5, '#D2402F')}${rect(166, 140, 16, 8, 3, '#1F1A17')}
  ${circ(120, 128, 26, SK)}
  ${rect(98, 122, 44, 11, 4, '#1F1A17')}${path('M104 124 L112 124', '', 'stroke="#fff" stroke-width="2.5" fill="none"')}
  ${mouth(120, 144, 8)}
  ${ell(120, 106, 48, 11, '#C8A872')}${rect(98, 68, 44, 42, 12, '#C8A872')}
  ${rect(98, 98, 44, 8, 2, '#8B6B4A')}
  ${rect(104, 50, 16, 20, 4, '#D2402F')}${rect(120, 50, 16, 20, 4, '#3F6FD1')}
  <path d="M96 44 l-12 -8 M144 44 l12 -8 M120 40 l0 -14" stroke="#F8E27A" stroke-width="4" stroke-linecap="round"/>
  </g>`;

persos.reggie = () => `
  <g>
  <!-- écran + ombre géante -->
  ${rect(96, 20, 134, 220, 6, '#F6EEDD')}
  <g fill="${O}" stroke="${O}" stroke-width="4" stroke-linejoin="round">
    <path d="M122 232 L122 170 Q122 150 140 146 L130 90 L100 72 L108 60 L140 70 L150 50 Q163 32 176 50 L186 70 L218 60 L226 72 L196 92 L188 146 Q206 150 206 170 L206 232 Z"/>
  </g>
  <path d="M150 50 L163 14 L176 50 Z" fill="${O}" stroke="${O}"/>
  <!-- ombre portée au sol -->
  <path d="M96 240 L230 240 L238 262 L96 262 Z" fill="${O}" opacity=".35" stroke="none"/>
  <!-- cône de lumière -->
  <path d="M42 222 L96 30 L96 240 Z" fill="#F8E27A" opacity=".45" stroke="none"/>
  <!-- projecteur + projectionniste -->
  ${rect(14, 214, 34, 26, 5, '#6B6F78')}${circ(22, 208, 10, '#8E96A3')}${circ(38, 208, 10, '#8E96A3')}
  ${rect(8, 240, 8, 45, 2, '#6B6F78')}${rect(42, 240, 8, 45, 2, '#6B6F78')}
  ${rect(56, 250, 18, 22, 5, '#4A4F3A')}${circ(65, 242, 11, SK)}${rect(56, 232, 18, 6, 2, '#1F1A17')}
  ${rect(58, 270, 6, 15, 3, '#1F1A17')}${rect(66, 270, 6, 15, 3, '#1F1A17')}
  </g>`;

persos.walt = () => `
  <g>
  ${rect(90, 262, 28, 23, 8, '#1F1A17')}${rect(124, 262, 28, 23, 8, '#1F1A17')}
  ${rect(88, 214, 28, 54, 8, '#3E6B4B')}${rect(124, 214, 28, 54, 8, '#3E6B4B')}
  ${rect(80, 156, 80, 68, 16, '#8A9A5B')}
  ${rect(88, 190, 24, 22, 4, '#6F7D45')}${rect(128, 190, 24, 22, 4, '#6F7D45')}
  ${circ(100, 172, 5, '#F2C230')}${circ(140, 172, 5, '#E8503A')}
  ${rect(54, 162, 28, 56, 14, '#8A9A5B')}${circ(68, 222, 13, SK)}
  ${rect(158, 150, 28, 52, 14, '#8A9A5B')}${circ(172, 146, 13, SK)}
  ${line('M172 146 Q190 50 120 16', 'stroke-width="5" stroke="#6E5232"')}
  ${line('M120 16 Q60 20 50 120', 'stroke-width="2.5" stroke="#8E96A3"')}
  ${line('M50 120 q-8 8 0 14 q8 -2 6 -10', 'stroke-width="3.5" stroke="#8E96A3"')}
  ${ell(46, 160, 22, 11, '#4FA3E0')}${path('M24 160 L10 148 L10 172 Z', '#4FA3E0')}${circ(54, 156, 3, O)}
  ${circ(120, 130, 26, SK)}
  ${eyes(120, 132, 9, 3.2)}${mouth(120, 146, 7)}
  ${path('M96 148 Q120 142 144 148 Q132 160 120 156 Q108 160 96 148 Z', '#B8B2A3')}
  ${ell(120, 112, 44, 10, '#D9C88A')}${rect(98, 82, 44, 34, 10, '#D9C88A')}
  ${rect(98, 100, 44, 8, 2, '#3E6B4B')}${circ(106, 114, 5, '#E8503A')}${circ(134, 114, 5, '#F2C230')}
  </g>`;

export default persos;
