// Cache partagé des glTF : un même fichier (persos, pack d'animation) n'est téléchargé et décodé qu'une fois,
// quel que soit le module qui le demande. Décodeur meshopt branché (EXT_meshopt_compression des packs KayKit).
// Les appelants clonent ce qu'ils modifient : l'objet rendu est partagé.
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

let sharedLoader: GLTFLoader | null = null;
function getLoader(): GLTFLoader {
  if (!sharedLoader) {
    sharedLoader = new GLTFLoader();
    sharedLoader.setMeshoptDecoder(MeshoptDecoder);
  }
  return sharedLoader;
}

const cache = new Map<string, Promise<GLTF>>();

/** Charge `url` une seule fois ; les appels suivants reçoivent la même promesse. Un échec sort du cache. */
export function loadGltf(url: string): Promise<GLTF> {
  let p = cache.get(url);
  if (!p) {
    p = getLoader().loadAsync(url);
    cache.set(url, p);
    p.catch(() => { if (cache.get(url) === p) cache.delete(url); });
  }
  return p;
}
