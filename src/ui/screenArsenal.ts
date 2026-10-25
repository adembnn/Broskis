// Arsenal, 3 emplacements par joueur (touches 1 2 3 du combat) : râtelier des 8 armes du catalogue (stickers).
// Les 3 emplacements partent déjà remplis (une arme par catégorie) : « Ready! » est actif tout de suite, toucher un
// emplacement puis une arme la remplace.
import type { PlayerId, Weapon } from '../core/types';
import { armesDuCatalogue } from '../gameplay/catalogue';
import { button, clear, el, menuScreen } from './dom';
import { categoryTag } from './icons';
import { weaponSticker } from './sticker2d';

export interface ArsenalResult {
  weapons: [Weapon[], Weapon[]];
}

function slotTile(index: number, weapon: Weapon | null, active: boolean, onClick: () => void): HTMLDivElement {
  const tile = el('div', `arsenal-slot${active ? ' active' : ''}${weapon ? '' : ' empty'}`);
  tile.append(el('kbd', 'key slot-key', String(index + 1)));
  if (weapon) {
    tile.append(weaponSticker(weapon, 'slot-sticker'), el('strong', 'slot-name', weapon.name), categoryTag(weapon));
  } else {
    tile.append(el('div', 'slot-hole'), el('p', 'slot-empty-hint', active ? 'Pick below' : 'Empty'));
  }
  tile.setAttribute('role', 'button');
  tile.addEventListener('click', onClick);
  return tile;
}

function rackTile(weapon: Weapon, onClick: () => void): HTMLDivElement {
  const tile = el('div', 'rack-tile');
  tile.tabIndex = 0;
  tile.setAttribute('role', 'button');
  tile.append(weaponSticker(weapon, 'rack-sticker'), el('strong', 'rack-name', weapon.name), categoryTag(weapon));
  const pick = () => onClick();
  tile.addEventListener('click', pick);
  tile.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      pick();
    }
  });
  return tile;
}

function pickArsenal(screenLayer: HTMLElement, player: PlayerId): Promise<Weapon[]> {
  clear(screenLayer);
  const { root, card } = menuScreen(`arsenal-card p${player + 1}`);
  const head = el('div', 'screen-head');
  head.append(el('span', `ptoken p${player + 1}`, `P${player + 1}`), el('h2', 'b-title', 'Pick 3 weapons'));
  card.append(head);

  const slots: (Weapon | null)[] = [null, null, null];
  let current = 0;
  const slotsRow = el('div', 'arsenal-slots');
  const rack = el('div', 'weapon-rack');
  const confirmBtn = button('', 'b-btn cta');
  confirmBtn.disabled = true;
  const foot = el('div', 'screen-foot');
  foot.append(confirmBtn);
  card.append(slotsRow, rack, foot);
  screenLayer.append(root);

  function renderSlots() {
    clear(slotsRow);
    slots.forEach((w, i) =>
      slotsRow.append(
        slotTile(i, w, i === current, () => {
          current = i;
          renderSlots();
        }),
      ),
    );
    const filled = slots.filter(Boolean).length;
    confirmBtn.disabled = filled < 3;
    confirmBtn.textContent = filled < 3 ? `Pick ${3 - filled} more` : 'Ready!';
  }
  function assign(weapon: Weapon, slotIndex = current) {
    slots[slotIndex] = { ...weapon, id: `${weapon.id}-p${player}-${slotIndex}` };
    const next = slots.findIndex((w) => !w);
    current = next !== -1 ? next : (slotIndex + 1) % slots.length; // tout est rempli : l'arme suivante remplace le suivant
    renderSlots();
  }
  defaultArsenal().forEach((w, i) => {
    slots[i] = { ...w, id: `${w.id}-p${player}-${i}` };
  });
  current = 0;
  renderSlots();
  for (const arme of armesDuCatalogue()) rack.append(rackTile(arme, () => assign(arme)));

  return new Promise((resolve) => {
    confirmBtn.addEventListener('click', () => {
      if (slots.every((w): w is Weapon => !!w)) resolve(slots as Weapon[]);
    });
  });
}

/** Arsenal par défaut, fixe : la première arme de chaque catégorie, complétée dans l'ordre du râtelier. */
function defaultArsenal(): Weapon[] {
  const all = armesDuCatalogue();
  const picked: Weapon[] = [];
  for (const w of all) if (picked.length < 3 && !picked.some((p) => p.category === w.category)) picked.push(w);
  for (const w of all) if (picked.length < 3 && !picked.includes(w)) picked.push(w);
  return picked;
}

/** Contre le bot : 3 armes différentes tirées au hasard, une par catégorie autant que possible. */
function aiArsenal(): Weapon[] {
  const pool = armesDuCatalogue().sort(() => Math.random() - 0.5);
  const picked: Weapon[] = [];
  for (const w of pool) if (picked.length < 3 && !picked.some((p) => p.category === w.category)) picked.push(w);
  for (const w of pool) if (picked.length < 3 && !picked.includes(w)) picked.push(w);
  return picked.map((w, i) => ({ ...w, id: `${w.id}-p1-${i}` }));
}

export async function runArsenal(screenLayer: HTMLElement, vsAI = false): Promise<ArsenalResult> {
  const p0 = await pickArsenal(screenLayer, 0);
  const p1 = vsAI ? aiArsenal() : await pickArsenal(screenLayer, 1);
  return { weapons: [p0, p1] };
}
