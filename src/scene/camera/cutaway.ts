// Découpe de vue (fiche #13, gymnase) : le décor FUSIONNÉ d'une salle (quelques gros maillages) ne peut pas s'estomper objet
// par objet comme le fait occlusion.ts (un maillage = toute la salle). Ici le fondu est dans le shader : tout fragment du décor
// qui se trouve entre la caméra de la vue et un combattant, dans un cône étroit autour de la ligne de visée, est tramé
// (motif de Bayer 4x4, bords doux) puis abandonné. Le décor ne masque donc jamais un combattant, sans maillage de plus ni
// matériau cloné : zéro appel de dessin ajouté. Les 3 uniformes sont partagés par tous les matériaux patchés et réécrits
// avant chaque vue (camera/index.ts, onBeforeView). Hors map qui l'active, aucun matériau n'est patché : coût nul.
import * as THREE from 'three';

export const CUTAWAY = {
  /** Rayon (m) du cône : `proche` côté caméra, `loin` côté combattant ; `garde` = distance (m) devant le combattant où rien n'est coupé. */
  proche: 1.7, loin: 0.75, garde: 0.5,
};

const uniforms = {
  uCutCam: { value: new THREE.Vector3() },
  uCutA: { value: new THREE.Vector3() },
  uCutB: { value: new THREE.Vector3() },
  uCutOn: { value: new THREE.Vector2(0, 0) }, // x : cible A active, y : cible B active
  uCutR: { value: new THREE.Vector3(CUTAWAY.proche, CUTAWAY.loin, CUTAWAY.garde) },
};

/** Vue qui va être dessinée : position de la caméra et torses des combattants (null = pas de cible). */
export function setCutawayView(cam: THREE.Vector3, a: THREE.Vector3 | null, b: THREE.Vector3 | null): void {
  uniforms.uCutCam.value.copy(cam);
  if (a) uniforms.uCutA.value.copy(a);
  if (b) uniforms.uCutB.value.copy(b);
  uniforms.uCutOn.value.set(a ? 1 : 0, b ? 1 : 0);
}

const DECL = /* glsl */ `
varying vec3 vCutW;
`;
const FRAG_DECL = /* glsl */ `
varying vec3 vCutW;
uniform vec3 uCutCam;
uniform vec3 uCutA;
uniform vec3 uCutB;
uniform vec2 uCutOn;
uniform vec3 uCutR;
float cutAlpha(vec3 w, vec3 t) {
  vec3 d = t - uCutCam;
  float L = max(length(d), 0.001);
  float u = dot(w - uCutCam, d) / (L * L);
  if (u <= 0.0 || u * L >= L - uCutR.z) return 0.0;
  float h = length(w - (uCutCam + d * u));
  float R = mix(uCutR.x, uCutR.y, u);
  return 1.0 - smoothstep(R * 0.55, R, h);
}
float cutBayer(vec2 p) {
  int x = int(mod(p.x, 4.0)); int y = int(mod(p.y, 4.0));
  int i = x + y * 4;
  float m[16] = float[16](0.0, 8.0, 2.0, 10.0, 12.0, 4.0, 14.0, 6.0, 3.0, 11.0, 1.0, 9.0, 15.0, 7.0, 13.0, 5.0);
  return (m[i] + 0.5) / 16.0;
}
`;
const FRAG_TEST = /* glsl */ `
{
  float ca = max(uCutOn.x > 0.5 ? cutAlpha(vCutW, uCutA) : 0.0, uCutOn.y > 0.5 ? cutAlpha(vCutW, uCutB) : 0.0);
  if (ca > cutBayer(gl_FragCoord.xy)) discard;
}
`;

/** Ajoute la découpe de vue au matériau (Standard ou Basic). À appeler avant le premier rendu du matériau. */
export function patchCutaway(mat: THREE.Material): void {
  const prev = mat.onBeforeCompile;
  mat.onBeforeCompile = (shader, renderer) => {
    prev?.call(mat, shader, renderer);
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\n' + DECL)
      // BatchedMesh : la matrice de l'instance (batchingMatrix, déclarée par <batching_vertex>) s'applique avant la matrice du modèle.
      .replace('#include <project_vertex>', '#include <project_vertex>\n  vec4 cutP = vec4(transformed, 1.0);\n  #ifdef USE_BATCHING\n  cutP = batchingMatrix * cutP;\n  #endif\n  vCutW = (modelMatrix * cutP).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + FRAG_DECL)
      .replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n' + FRAG_TEST);
  };
  const key = mat.customProgramCacheKey.bind(mat);
  mat.customProgramCacheKey = () => key() + '|cutaway';
}
