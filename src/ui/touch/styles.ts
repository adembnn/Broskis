// Feuille des commandes tactiles. Couleurs, polices, traits et durées : variables --b-* posées par theme.ts
// d'après src/art/tokens.js. Positions et tailles : layout.ts, passées en variables sur chaque élément.

export const TOUCH_CSS = `
.touch-layer { position:absolute; inset:0; z-index:4; pointer-events:none; user-select:none; -webkit-user-select:none;
  -webkit-touch-callout:none; -webkit-tap-highlight-color:transparent; }
.touch-layer[hidden] { display:none; }
.touch-stick-zone { position:absolute; left:0; top:0; bottom:0; width:var(--zone-w); pointer-events:auto; touch-action:none; }
.touch-stick { position:absolute; left:0; top:0; width:var(--base); height:var(--base); margin:calc(var(--base) / -2) 0 0 calc(var(--base) / -2);
  border-radius:50%; background:var(--b-voile); border:var(--b-trait) solid var(--b-vinyle); opacity:.45;
  transition:opacity var(--b-t-snap) var(--b-sortie); pointer-events:none; }
.touch-stick.on { opacity:1; transition:none; }
.touch-knob { position:absolute; left:50%; top:50%; width:var(--knob); height:var(--knob); margin:calc(var(--knob) / -2) 0 0 calc(var(--knob) / -2);
  border-radius:50%; background:var(--b-p1); border:var(--b-trait) solid var(--b-encre); box-shadow:0 0 0 var(--b-lisere) var(--b-vinyle); }
.touch-btn { position:absolute; width:var(--sz); height:var(--sz); right:calc(var(--r) + var(--safe-right, 0px)); bottom:calc(var(--b) + var(--safe-bottom, 0px));
  display:grid; place-items:center; border-radius:50%; pointer-events:auto; touch-action:none; cursor:pointer;
  font:400 calc(var(--sz) * .24)/1 var(--b-display); letter-spacing:.02em; color:var(--b-encre);
  background:var(--b-papier); border:var(--b-trait) solid var(--b-encre); box-shadow:0 var(--b-epaisseur) 0 var(--b-encre);
  transition:transform var(--b-t-snap) var(--b-claque), box-shadow var(--b-t-snap) var(--b-sortie), background var(--b-t-snap) var(--b-sortie); }
.touch-btn.down { transform:translateY(var(--b-epaisseur)); box-shadow:0 0 0 var(--b-encre); transition-duration:0s; }
.touch-btn .touch-label { position:relative; z-index:1; -webkit-text-stroke:var(--b-lisere) var(--b-vinyle); paint-order:stroke fill; }
.touch-fire { background:var(--b-p1); }
.touch-fire .touch-charge { position:absolute; inset:var(--b-lisere); border-radius:50%; background:var(--b-alerte);
  transform:scale(var(--charge, 0)); pointer-events:none; }
.touch-fire.cooling { background:var(--b-carton); }
.touch-fire.cooling .touch-label { opacity:.6; }
.touch-parry { background:var(--b-vinyle); }
.touch-parry .touch-ring { position:absolute; inset:calc(var(--b-trait) * -2); border-radius:50%; border:var(--b-trait) solid var(--b-alerte);
  opacity:0; pointer-events:none; }
.touch-parry.alert { background:var(--b-alerte); transform:scale(var(--alert-scale));
  box-shadow:0 var(--b-epaisseur) 0 var(--b-encre), 0 0 0 var(--b-marge) var(--b-alerte); }
.touch-parry.alert.down { transform:scale(var(--alert-scale)) translateY(var(--b-epaisseur)); }
.touch-parry.alert .touch-ring { opacity:1; animation:touchRingClose var(--eta, 400ms) linear forwards; }
@keyframes touchRingClose { from { transform:scale(var(--ring-from)); } to { transform:scale(1); } }
.hud-root.touch .half.p1 .wcard { pointer-events:auto; touch-action:none; cursor:pointer; }
/* Les cartes d'arme passent au-dessus de la zone du joystick ; l'encart du bot monte en haut à droite pour
   libérer les boutons (provisoire, en attendant les maquettes du HUD mobile). */
.hud-root.touch .half.p1 .wbar { position:relative; z-index:5; }
.hud-root.touch.solo .half.p2 .half-bottom { top:calc(var(--b-marge) * 2 + var(--safe-top, 0px)); bottom:auto;
  right:calc(var(--b-marge) * 2 + var(--safe-right, 0px)); }
.hud-root.touch .wcard-keyslot, .hud-root.touch .pring-key { display:none; }
@media (prefers-reduced-motion: reduce) { .touch-btn, .touch-stick { transition:none; } }
`;
