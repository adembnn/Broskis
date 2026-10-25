// Configuration Vite du jeu : site statique (aucune route serveur), three.js et Rapier dans leurs propres fichiers.
import { defineConfig } from 'vite';

export default defineConfig({
  // Les copies de travail des agents (.claude/worktrees, chacune avec son node_modules et son dist), les captures
  // et les rapports ne font pas partie du jeu : ne pas les surveiller ni les analyser (serveur de dev figé sinon).
  server: {
    watch: { ignored: ['**/.claude/**', '**/captures/**', '**/reports/**', '**/dist/**', '**/dashboard/**'] },
  },
  optimizeDeps: { entries: ['index.html'] },
  build: {
    // Lot LPERF : three.js et Rapier (wasm inclus) dans leurs propres fichiers, à côté du code du jeu.
    rolldownOptions: {
      output: {
        codeSplitting: {
          groups: [
            { name: 'three', test: /node_modules[\\/]three[\\/]/ },
            { name: 'rapier', test: /node_modules[\\/]@dimforge[\\/]/ },
          ],
        },
      },
    },
    chunkSizeWarningLimit: 4500, // Rapier -compat embarque son wasm en base64 (4,3 Mo) : voir plan/rendus/LPERF.md
  },
});
