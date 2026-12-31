// Exporte les schémas Excalidraw des cours en SVG, avec la vraie bibliothèque d'Excalidraw.
//
//   courses/<cours>/schemas/<nom>.excalidraw   (la source : s'ouvre et se retouche sur excalidraw.com)
//   → frontend/public/schemas/<cours>/<nom>.svg (l'image affichée dans le cours)
//
// Usage (depuis frontend/) : node scripts/schemas/exporter.mjs [motif]
// Il faut un accès à Internet : la bibliothèque est chargée depuis esm.sh.
import { chromium } from "@playwright/test";
import { mkdir, readdir, readFile, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const EXCALIDRAW = "https://esm.sh/@excalidraw/excalidraw@0.18.0?bundle-deps";
const ICI = path.dirname(fileURLToPath(import.meta.url));
const DEPOT = path.resolve(ICI, "../../..");
const SORTIE = path.join(DEPOT, "frontend/public/schemas");
const motif = process.argv[2] ?? "";

const sources = [];
for (const cours of await readdir(path.join(DEPOT, "courses"), { withFileTypes: true })) {
  if (!cours.isDirectory()) continue;
  const dossier = path.join(DEPOT, "courses", cours.name, "schemas");
  const fichiers = await readdir(dossier).catch(() => []);
  for (const f of fichiers.filter((n) => n.endsWith(".excalidraw"))) {
    if (`${cours.name}/${f}`.includes(motif)) sources.push({ cours: cours.name, nom: f.replace(/\.excalidraw$/, ""), chemin: path.join(dossier, f) });
  }
}
if (sources.length === 0) throw new Error(`aucun schéma à exporter (motif : « ${motif} »)`);

const navigateur = await chromium.launch();
const page = await navigateur.newPage();
await page.setContent(`<!doctype html><meta charset="utf-8"><script type="module">
  import { exportToSvg, restoreElements } from "${EXCALIDRAW}";
  window.exporter = async (scene) => {
    const elements = restoreElements(scene.elements, null, { refreshDimensions: false, repairBindings: true });
    const svg = await exportToSvg({
      elements,
      files: scene.files ?? {},
      appState: { exportBackground: false, exportWithDarkMode: false, exportScale: 1, exportPadding: 32 },
    });
    return svg.outerHTML;
  };
  window.pret = true;
</script>`);
await page.waitForFunction(() => window.pret === true, null, { timeout: 120_000 });

for (const s of sources) {
  const scene = JSON.parse(await readFile(s.chemin, "utf-8"));
  const svg = await page.evaluate((sc) => window.exporter(sc), scene);
  await mkdir(path.join(SORTIE, s.cours), { recursive: true });
  const cible = path.join(SORTIE, s.cours, `${s.nom}.svg`);
  await writeFile(cible, svg, "utf-8");
  console.log(`${s.cours}/${s.nom} → ${path.relative(DEPOT, cible)} (${Math.round(svg.length / 1024)} Ko)`);
}
await navigateur.close();
