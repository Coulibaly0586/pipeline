// Petites briques pour écrire un schéma Excalidraw en code (le fichier .excalidraw produit
// s'ouvre et se retouche ensuite sur excalidraw.com). Palette et police d'Excalidraw.

export const COULEURS = {
  encre: "#1e1e1e",
  bleu: "#a5d8ff",
  vert: "#b2f2bb",
  jaune: "#ffec99",
  rouge: "#ffc9c9",
  violet: "#d0bfff",
  orange: "#ffd8a8",
  gris: "#e9ecef",
  cyan: "#99e9f2",
  // traits des zones (réseaux, machines…)
  zoneBleue: "#1971c2",
  zoneVerte: "#2f9e44",
  zoneViolette: "#6741d9",
  zoneOrange: "#e8590c",
  zoneGrise: "#868e96",
};

const POLICE = 5; // Excalifont, l'écriture manuscrite d'Excalidraw
let graine = 1;
const id = (prefixe) => `${prefixe}-${graine++}`;
const base = (type, x, y, width, height, extra = {}) => ({
  id: extra.id ?? id(type),
  type,
  x,
  y,
  width,
  height,
  angle: 0,
  strokeColor: COULEURS.encre,
  backgroundColor: "transparent",
  fillStyle: "solid",
  strokeWidth: 2,
  strokeStyle: "solid",
  roughness: 1,
  opacity: 100,
  groupIds: [],
  frameId: null,
  roundness: null,
  seed: 1000 + graine * 7919,
  version: 1,
  versionNonce: 1000 + graine * 104729,
  isDeleted: false,
  boundElements: [],
  updated: 1,
  link: null,
  locked: false,
  ...extra,
});

// Largeur approximative d'un texte en Excalifont (recalculée par Excalidraw à l'ouverture)
const largeur = (texte, taille) => Math.max(...texte.split("\n").map((l) => l.length)) * taille * 0.64;
const hauteur = (texte, taille) => texte.split("\n").length * taille * 1.25;

export function texte(x, y, contenu, { taille = 20, couleur = COULEURS.encre, align = "left", id: ident } = {}) {
  const w = largeur(contenu, taille);
  return base("text", align === "center" ? x - w / 2 : x, y, w, hauteur(contenu, taille), {
    id: ident,
    strokeColor: couleur,
    text: contenu,
    originalText: contenu,
    fontSize: taille,
    fontFamily: POLICE,
    textAlign: align,
    verticalAlign: "top",
    containerId: null,
    autoResize: true,
    lineHeight: 1.25,
  });
}

/** Une boîte avec son texte centré (forme : rectangle, ellipse ou losange). */
export function boite(ident, x, y, w, h, contenu, { fond = COULEURS.gris, forme = "rectangle", taille = 22, trait = "solid", hachures = false } = {}) {
  const forme_ = base(forme, x, y, w, h, {
    id: ident,
    backgroundColor: fond,
    fillStyle: hachures ? "hachure" : "solid",
    strokeStyle: trait,
    roundness: forme === "rectangle" ? { type: 3 } : { type: 2 },
  });
  const t = texte(x + w / 2, y + h / 2 - hauteur(contenu, taille) / 2, contenu, { taille, align: "center", id: `${ident}-texte` });
  t.containerId = ident;
  t.verticalAlign = "middle";
  forme_.boundElements.push({ type: "text", id: t.id });
  return [forme_, t];
}

/** Une zone en pointillés (un réseau, une machine) avec son titre en haut à gauche. */
export function zone(x, y, w, h, titre, couleur, { titreEnBas = false } = {}) {
  return [
    base("rectangle", x, y, w, h, { strokeColor: couleur, strokeStyle: "dashed", strokeWidth: 2, roundness: { type: 3 }, roughness: 1 }),
    texte(x + 14, titreEnBas ? y + h - 34 : y + 10, titre, { taille: 18, couleur }),
  ];
}

const centre = (e) => [e.x + e.width / 2, e.y + e.height / 2];

// Point du bord d'une boîte, dans la direction d'un autre point
function bord(e, vers) {
  const [cx, cy] = centre(e);
  const dx = vers[0] - cx;
  const dy = vers[1] - cy;
  const echelle = Math.min(Math.abs(e.width / 2 / (dx || 1e-9)), Math.abs(e.height / 2 / (dy || 1e-9)));
  return [cx + dx * echelle, cy + dy * echelle];
}

/**
 * Une flèche liée à deux boîtes (elle les suit quand on les déplace dans Excalidraw),
 * avec une étiquette facultative. de/vers : les éléments « forme » renvoyés par boite().
 */
export function fleche(de, vers, etiquette = null, { pointilles = false, double = false, tete = true, ecart = 8, decalage = [0, 0], depart = null, arrivee = null, couleur = COULEURS.encre, tailleEtiquette = 16 } = {}) {
  const a0 = depart ?? bord(de, centre(vers));
  const b0 = arrivee ?? bord(vers, centre(de));
  const lg = Math.hypot(b0[0] - a0[0], b0[1] - a0[1]);
  const ux = (b0[0] - a0[0]) / lg;
  const uy = (b0[1] - a0[1]) / lg;
  const a = [a0[0] + ux * ecart, a0[1] + uy * ecart];
  const b = [b0[0] - ux * ecart, b0[1] - uy * ecart];
  const f = base("arrow", a[0], a[1], Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]), {
    strokeColor: couleur,
    strokeStyle: pointilles ? "dashed" : "solid",
    roundness: { type: 2 },
    points: [
      [0, 0],
      [b[0] - a[0], b[1] - a[1]],
    ],
    lastCommittedPoint: null,
    startBinding: { elementId: de.id, focus: 0, gap: ecart },
    endBinding: { elementId: vers.id, focus: 0, gap: ecart },
    startArrowhead: double ? "arrow" : null,
    endArrowhead: tete ? "arrow" : null,
    elbowed: false,
  });
  de.boundElements.push({ type: "arrow", id: f.id });
  vers.boundElements.push({ type: "arrow", id: f.id });
  const sortie = [f];
  if (etiquette) {
    const t = texte((a[0] + b[0]) / 2 + decalage[0], (a[1] + b[1]) / 2 - 12 + decalage[1], etiquette, { taille: tailleEtiquette, align: "center", couleur: "#495057" });
    sortie.push(t);
  }
  return sortie;
}

/** Une flèche (ou un trait) entre deux points, liée à rien : diagrammes de séquence, repères. */
export function flecheLibre(a, b, etiquette = null, { pointilles = false, double = false, tete = true, couleur = COULEURS.encre, epaisseur = 2, decalage = [0, 0], tailleEtiquette = 16, couleurEtiquette = "#495057" } = {}) {
  const f = base("arrow", a[0], a[1], Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]), {
    strokeColor: couleur,
    strokeWidth: epaisseur,
    strokeStyle: pointilles ? "dashed" : "solid",
    roundness: { type: 2 },
    points: [
      [0, 0],
      [b[0] - a[0], b[1] - a[1]],
    ],
    lastCommittedPoint: null,
    startBinding: null,
    endBinding: null,
    startArrowhead: double ? "arrow" : null,
    endArrowhead: tete ? "arrow" : null,
    elbowed: false,
  });
  const sortie = [f];
  if (etiquette) {
    sortie.push(texte((a[0] + b[0]) / 2 + decalage[0], (a[1] + b[1]) / 2 - 24 + decalage[1], etiquette, { taille: tailleEtiquette, align: "center", couleur: couleurEtiquette }));
  }
  return sortie;
}

/** Un trait (sans pointe) qui passe par plusieurs points. */
export function ligne(points, { couleur = COULEURS.encre, epaisseur = 2, pointilles = false } = {}) {
  const [x0, y0] = points[0];
  const xs = points.map((p) => p[0]);
  const ys = points.map((p) => p[1]);
  return base("line", x0, y0, Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys), {
    strokeColor: couleur,
    strokeWidth: epaisseur,
    strokeStyle: pointilles ? "dashed" : "solid",
    roundness: { type: 2 },
    points: points.map(([x, y]) => [x - x0, y - y0]),
    lastCommittedPoint: null,
    startBinding: null,
    endBinding: null,
    startArrowhead: null,
    endArrowhead: null,
  });
}

export function fichier(elements) {
  return {
    type: "excalidraw",
    version: 2,
    source: "https://pipeline.techledger.io",
    elements: elements.flat(),
    appState: { viewBackgroundColor: "#ffffff", gridSize: 20 },
    files: {},
  };
}
