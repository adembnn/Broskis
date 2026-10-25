// Choix de posture du bot (lot RTBOT, sans réseau) : toutes les 6 s de combat, une règle locale fixe (localStance)
// choisit la posture selon le score, les %, la distance au bord et le temps restant. Le réflexe (bot.ts) l'applique.
// Quand la posture change, le bot lance une provocation courte (bulle + voix enregistrée).
import type { Ctx, PlayerId } from '../../core/types';
import { inFight } from '../phases';
import { getRuntime } from '../runtime';
import type { RealtimeBot } from './bot';
import type { Stance } from './levels';
import { showTauntBubble } from './taunt-bubble';

const FIRST_S = 2.5;
const PERIOD_S = 6;
const TAUNT_GAP_S = 9;

/** Ce que la règle locale lit du duel (bot = « me », humain = « foe »). */
export interface LocalDuel {
  stance: Stance;
  myPct: number; foePct: number;
  myStocks: number; foeStocks: number;
  myEdge: number; foeEdge: number;
  foeOff: boolean;
  timeLeft: number;
  humanParries: number; humanHits: number; botHits: number;
}

/** Règle déterministe, de la plus urgente à la plus banale. La dernière ligne alterne attaque et appât, pour que
 *  le bot change de tactique même quand le duel est équilibré. */
export function localStance(d: LocalDuel): Stance {
  if (d.foeOff || d.foeEdge < 1.5) return 'edgeguard';
  if (d.myEdge < 1.5 || d.myPct > d.foePct + 50) return 'defensive';
  const behind = d.myStocks < d.foeStocks || (d.myStocks === d.foeStocks && d.myPct > d.foePct);
  if (d.timeLeft < 30 && behind) return 'aggressive';
  if (d.humanParries >= 2) return 'bait';
  if (d.humanHits > d.botHits + 1) return 'defensive';
  if (d.myStocks > d.foeStocks) return 'bait';
  return d.stance === 'aggressive' ? 'bait' : 'aggressive';
}

/** Répliques fixes, une par posture, affichées quand la posture change. */
export const LOCAL_TAUNTS: Record<Stance, string> = {
  aggressive: 'Here I come!',
  defensive: 'Not so fast.',
  edgeguard: 'Mind the edge!',
  bait: 'Come and get me.',
};

export interface PostureStats {
  stanceChanges: number;
  lastStance: Stance | null;
  lastTaunt: string | null;
}

export function installPostures(ctx: Ctx, bot: RealtimeBot): PostureStats {
  const me: PlayerId = bot.me;
  const foe: PlayerId = bot.foe;
  const stats: PostureStats = { stanceChanges: 0, lastStance: null, lastTaunt: null };
  let window = { botHits: 0, humanHits: 0, humanParries: 0 };
  let nextAt = FIRST_S;
  let lastTauntAt = -Infinity;

  ctx.bus.on('match:start', () => {
    window = { botHits: 0, humanHits: 0, humanParries: 0 };
    nextAt = FIRST_S;
    lastTauntAt = -Infinity;
    Object.assign(stats, { stanceChanges: 0, lastStance: null, lastTaunt: null });
  });
  ctx.bus.on('parry:result', ({ player }) => {
    if (player === foe && ctx.state.vsAI) window.humanParries += 1;
  });
  ctx.bus.on('hit', ({ attacker, target }) => {
    if (!ctx.state.vsAI) return;
    if (attacker === me && target === foe) window.botHits += 1;
    if (attacker === foe && target === me) window.humanHits += 1;
  });

  function decide(): void {
    const st = ctx.state;
    const b = st.players[me];
    const h = st.players[foe];
    const edges = bot.edges();
    const stance = localStance({
      stance: bot.stance, myPct: b.pct, foePct: h.pct, myStocks: b.stocks, foeStocks: h.stocks,
      myEdge: edges.me, foeEdge: edges.foe, foeOff: h.onLedge || (!getRuntime().players[foe].grounded && edges.foe <= 0),
      timeLeft: st.timerLeft, humanParries: window.humanParries, humanHits: window.humanHits, botHits: window.botHits,
    });
    window = { botHits: 0, humanHits: 0, humanParries: 0 };
    if (stance === bot.stance) { stats.lastStance = bot.stance; return; }
    bot.setPlan(stance, null);
    stats.stanceChanges += 1;
    stats.lastStance = stance;
    const taunt = LOCAL_TAUNTS[stance];
    stats.lastTaunt = taunt;
    const now = ctx.loop.time;
    if (now - lastTauntAt < TAUNT_GAP_S) return;
    lastTauntAt = now;
    showTauntBubble(ctx, me, taunt, stance);
  }

  ctx.loop.addSystem('ai-postures', () => {
    if (!ctx.state.vsAI || !inFight(ctx)) return;
    const t = getRuntime().fightTime;
    if (t < nextAt) return;
    nextAt = t + PERIOD_S;
    decide();
  }, 38);

  return stats;
}
