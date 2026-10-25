// Interrupteurs du jeu, lus aux points d'entrée.
// IA_ACTIVE : décision du 2026-10-25, l'IA est désactivée, pas supprimée. À false, aucun appel réseau IA
// (/api/*), aucun écran IA (photo, scan, voix, Scandex) et aucune demande de caméra ou de micro.
// Le code IA reste dans src/ia/ ; le remettre à true rebranche tout.
export const IA_ACTIVE = false as boolean;
