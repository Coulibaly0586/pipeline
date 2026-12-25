// Plugins rehype maison, appliqués au rendu serveur du Markdown.
import type { Element, ElementContent, Root, RootContent, Text } from "hast";
import type { GlossaryTerm } from "./types";

type Parent = Root | Element;

// ------------------------------------------------------------------ glossaire

const SKIP = new Set(["code", "pre", "a", "h1", "h2", "h3", "h4", "h5", "h6", "kbd", "summary"]);
const escape = (word: string) => word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

/**
 * Souligne la PREMIÈRE apparition de chaque terme du glossaire dans le chapitre,
 * avec la définition en infobulle. `seen` est partagé entre les blocs Markdown
 * d'une même page : un terme n'est souligné qu'une fois par chapitre.
 */
export function rehypeGlossary({ terms, seen }: { terms: GlossaryTerm[]; seen: Set<string> }) {
  const byWord = new Map<string, GlossaryTerm>();
  for (const term of terms) for (const word of [term.term, ...term.aliases]) byWord.set(word.toLowerCase(), term);
  const words = [...byWord.keys()].sort((a, b) => b.length - a.length); // le plus long d'abord
  // Mot entier : pas collé à une lettre, un chiffre, « - » ou « _ », ni suivi de « .ext »
  const pattern = words.length
    ? new RegExp(`(?<![\\p{L}\\p{N}_-])(${words.map(escape).join("|")})(?![\\p{L}\\p{N}_-]|\\.\\p{L})`, "giu")
    : null;

  function tooltip(match: string, term: GlossaryTerm): Element {
    return {
      type: "element",
      tagName: "span",
      properties: { className: ["gloss"], tabIndex: 0, dataTerm: term.id },
      children: [
        { type: "text", value: match },
        {
          type: "element",
          tagName: "span",
          properties: { className: ["gloss-tip"], role: "tooltip" },
          children: [
            { type: "element", tagName: "strong", properties: {}, children: [{ type: "text", value: term.term }] },
            { type: "text", value: ` : ${term.definition}` },
          ],
        },
      ],
    };
  }

  function splitText(node: Text): ElementContent[] | null {
    if (!pattern) return null;
    const pieces: ElementContent[] = [];
    let last = 0;
    pattern.lastIndex = 0;
    for (let m = pattern.exec(node.value); m; m = pattern.exec(node.value)) {
      const term = byWord.get(m[1].toLowerCase());
      if (!term || seen.has(term.id)) continue;
      seen.add(term.id);
      if (m.index > last) pieces.push({ type: "text", value: node.value.slice(last, m.index) });
      pieces.push(tooltip(m[1], term));
      last = m.index + m[1].length;
    }
    if (pieces.length === 0) return null;
    if (last < node.value.length) pieces.push({ type: "text", value: node.value.slice(last) });
    return pieces;
  }

  function walk(parent: Parent) {
    const children: RootContent[] = [];
    for (const child of parent.children) {
      if (child.type === "element" && !SKIP.has(child.tagName)) walk(child);
      const replaced = child.type === "text" ? splitText(child) : null;
      if (replaced) children.push(...replaced);
      else children.push(child);
    }
    parent.children = children as Parent["children"];
  }

  return (tree: Root) => walk(tree);
}

// ------------------------------------------------------------------ onglets

/** Libellé d'onglet d'un bloc : ```bash tab="Ubuntu"``` → « Ubuntu ». */
function tabLabel(node: RootContent): string | null {
  if (node.type !== "element" || node.tagName !== "pre") return null;
  const code = node.children.find((c): c is Element => c.type === "element" && c.tagName === "code");
  const meta = (code?.data as { meta?: string } | undefined)?.meta ?? "";
  const match = /tab=(?:"([^"]+)"|(\S+))/.exec(meta);
  return match ? (match[1] ?? match[2]) : null;
}

/** Regroupe des blocs de code consécutifs portant `tab="..."` en un seul bloc à onglets. */
export function rehypeCodeTabs() {
  function walk(parent: Parent) {
    const out: RootContent[] = [];
    let group: Element[] = [];
    const flush = () => {
      if (group.length >= 2) {
        out.push({
          type: "element",
          tagName: "div",
          properties: { className: ["code-tabs"], dataLabels: JSON.stringify(group.map((g) => tabLabel(g))) },
          children: group,
        });
      } else out.push(...group);
      group = [];
    };
    for (const child of parent.children) {
      if (tabLabel(child)) {
        group.push(child as Element);
        continue;
      }
      if (child.type === "text" && !child.value.trim() && group.length) continue; // retours à la ligne entre blocs
      flush();
      if (child.type === "element") walk(child);
      out.push(child);
    }
    flush();
    parent.children = out as Parent["children"];
  }
  return (tree: Root) => walk(tree);
}
