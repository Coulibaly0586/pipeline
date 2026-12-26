// Reconnaît, dans un bloc de code sans langage, une arborescence de fichiers ou un schéma
// en texte, pour les afficher autrement qu'en code (FileTree, Diagram). Fonctions pures.

const BOX = /[─│┌┐└┘├┤┬┴┼═╧╪╤║▼▲►◄●]/;

export type TreeNode = {
  depth: number;
  name: string;
  note: string | null;
  /** Pour chaque niveau au-dessus : un trait vertical continue-t-il ? */
  guides: boolean[];
  last: boolean;
  kind: "dir" | "file" | "concept";
};

const FILE_NAME = /^[\w.@{}+-]+(\/[\w.@{}+-]+)*$/;

/** Une arborescence « tree » (├── └── │) ; null si le bloc n'en est pas une. */
export function parseTree(text: string): TreeNode[] | null {
  const lines = text.replace(/\s+$/, "").split("\n");
  const raw: Omit<TreeNode, "kind">[] = [];
  let branches = 0;
  for (const line of lines) {
    if (!line.trim()) return null;
    let i = 0;
    const guides: boolean[] = [];
    while (line.startsWith("│   ", i) || (line.startsWith("    ", i) && raw.length > 0)) {
      guides.push(line[i] === "│");
      i += 4;
    }
    let rest: string;
    let last = false;
    let depth: number;
    if (line.startsWith("├── ", i) || line.startsWith("└── ", i)) {
      last = line[i] === "└";
      rest = line.slice(i + 4);
      depth = guides.length + 1;
      branches++;
    } else if (guides.length === 0 && i === 0) {
      rest = line;
      depth = 0;
    } else {
      return null;
    }
    const [name, ...note] = rest.split("←");
    if (!name.trim() || BOX.test(rest)) return null;
    raw.push({ depth, name: name.trim(), note: note.length ? note.join("←").trim() : null, guides, last });
  }
  if (branches < 2) return null;
  return raw.map((node, k) => {
    const hasChildren = raw[k + 1]?.depth > node.depth;
    const kind = node.name.endsWith("/") || (hasChildren && FILE_NAME.test(node.name))
      ? "dir"
      : FILE_NAME.test(node.name)
        ? "file"
        : "concept";
    return { ...node, kind };
  });
}

export type FlowNode = { title: string; captions: string[] };
export type FlowArrow = { label: string | null; dir: "right" | "left"; note: string[] };
export type Flow = { nodes: FlowNode[]; arrows: FlowArrow[] };

const ARROW = /(◄)?──(?:([^─►◄]+?)──)?(►)?/g;

/**
 * Un flux sur une ligne (« a ──label──► b ◄── c »), avec d'éventuelles légendes alignées
 * sous chaque étape aux lignes suivantes ; null si le schéma est plus complexe.
 */
export function parseFlow(text: string): Flow | null {
  const lines = text.replace(/\s+$/, "").split("\n").filter((l) => l.trim());
  if (lines.length === 0 || lines.length > 4) return null;
  const [head, ...captions] = lines;
  if (captions.some((l) => BOX.test(l) || /->|→/.test(l))) return null;
  if (/[│┌┐└┘├┤┬┴┼═▼▲●]/.test(head)) return null;

  const nodes: (FlowNode & { start: number })[] = [];
  const arrows: (FlowArrow & { start: number; end: number })[] = [];
  let cursor = 0;
  const pushNode = (from: number, to: number) => {
    const segment = head.slice(from, to);
    const title = segment.trim();
    if (!title) return false;
    nodes.push({ title, captions: [], start: from + segment.indexOf(title) });
    return true;
  };
  for (const m of head.matchAll(ARROW)) {
    const [, left, label, right] = m;
    if (!left && !right) return null;
    if (!pushNode(cursor, m.index)) return null;
    arrows.push({
      label: label?.trim() || null,
      dir: right ? "right" : "left",
      note: [],
      start: m.index,
      end: m.index + m[0].length,
    });
    cursor = m.index + m[0].length;
  }
  if (arrows.length === 0 || !pushNode(cursor, head.length)) return null;

  for (const line of captions) {
    for (const m of line.matchAll(/\S+(?: \S+)*/g)) {
      // Entièrement sous une flèche : une précision sur la flèche (« (socket docker.sock) »)
      const end = m.index + m[0].length;
      const arrow = arrows.find((a) => m.index >= a.start - 2 && end <= a.end + 2);
      if (arrow) {
        arrow.note.push(m[0]);
        continue;
      }
      // Sinon, l'étape dont le début est le plus proche, à gauche, de la légende
      let target = 0;
      nodes.forEach((n, k) => {
        if (n.start <= m.index + 2) target = k;
      });
      nodes[target].captions.push(m[0]);
    }
  }
  return {
    nodes: nodes.map(({ title, captions: c }) => ({ title, captions: c })),
    arrows: arrows.map(({ label, dir, note }) => ({ label, dir, note })),
  };
}

/** Un schéma dessiné en caractères de cadre ou avec des flèches. */
export function isDiagram(text: string): boolean {
  return BOX.test(text);
}
