// Worker de l'atelier du sticker (lot saccades2) : décodage de l'image, détourage, contour, extrusion et coussins
// hors du fil principal. Sur Pixel 7 ralenti 4 fois, ce calcul bloquait l'image 500 à 780 ms d'un coup.
// Renvoie les tableaux de la géométrie (transférés, sans copie) et la texture détourée en ImageBitmap déjà
// retournée verticalement (à poser avec flipY = false).
import { fabriquer, tampons, type ReglagesSticker } from './atelier';

export interface DemandeAtelier { id: number; src: string | ImageBitmap; opts: ReglagesSticker }

self.onmessage = async (e: MessageEvent<DemandeAtelier>) => {
  const { id, src, opts } = e.data;
  try {
    let source: ImageBitmap;
    if (typeof src === 'string') {
      const rep = await fetch(src);
      if (!rep.ok) throw new Error(`image ${rep.status} ${src}`);
      source = await createImageBitmap(await rep.blob());
    } else source = src;
    const { donnees, texture } = fabriquer(source, opts);
    source.close();
    const image = donnees.vide ? null
      : await createImageBitmap(texture, { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
    const transfert: Transferable[] = tampons(donnees);
    if (image) transfert.push(image);
    self.postMessage({ id, donnees, image }, { transfer: transfert });
  } catch (err) {
    self.postMessage({ id, erreur: String((err as Error)?.message ?? err) });
  }
};
