import { Fragment } from "react";
import type { Flow, TreeNode } from "@/lib/schema";

function NodeIcon({ kind }: { kind: TreeNode["kind"] }) {
  if (kind === "concept") return <span className="tree-dot" aria-hidden />;
  return (
    <svg className={`tree-icon is-${kind}`} width="16" height="16" viewBox="0 0 24 24" aria-hidden>
      {kind === "dir" ? (
        <path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h4.6l2 2.2h8.4A1.5 1.5 0 0 1 21 8.7v9.8a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5Z" />
      ) : (
        <>
          <path d="M6 3h8l4 4v14H6Z" />
          <path d="M14 3v4h4" className="tree-fold" />
        </>
      )}
    </svg>
  );
}

/** Une arborescence de fichiers : dossiers, fichiers, traits de liaison et commentaires. */
export function FileTree({ nodes }: { nodes: TreeNode[] }) {
  return (
    <figure className="schema schema-tree">
      <figcaption className="schema-head">Arborescence</figcaption>
      <ul className="tree" aria-label="Arborescence">
        {nodes.map((n, k) => (
          <li key={k} className="tree-row">
            <span className="tree-main">
              {n.guides.map((g, j) => (
                <span key={j} className={`tree-guide ${g ? "is-line" : ""}`} aria-hidden />
              ))}
              {n.depth > 0 && <span className={`tree-branch ${n.last ? "is-last" : ""}`} aria-hidden />}
              <span className="tree-label">
                <NodeIcon kind={n.kind} />
                <span className={`tree-name is-${n.kind}`}>{n.name}</span>
                {/* Sur mobile, le commentaire passe sous le nom (une seule des deux versions est affichée) */}
                {n.note && <span className="tree-note-inline">{n.note}</span>}
              </span>
            </span>
            <span className="tree-note">{n.note}</span>
          </li>
        ))}
      </ul>
    </figure>
  );
}

/** Un flux sur une ligne : des étapes reliées par des flèches légendées. */
export function FlowDiagram({ flow }: { flow: Flow }) {
  return (
    <figure className="schema schema-flow">
      <figcaption className="schema-head">Schéma</figcaption>
      <ol className="flow">
        {flow.nodes.map((node, k) => (
          <Fragment key={k}>
            {k > 0 && (
              <li className={`flow-arrow is-${flow.arrows[k - 1].dir}`} aria-hidden={!flow.arrows[k - 1].label && flow.arrows[k - 1].note.length === 0}>
                {flow.arrows[k - 1].label && <span className="flow-arrow-label">{flow.arrows[k - 1].label}</span>}
                <svg width="34" height="12" viewBox="0 0 34 12" aria-hidden>
                  {flow.arrows[k - 1].dir === "right" ? (
                    <path d="M1 6h30M26 1.5 31.5 6 26 10.5" />
                  ) : (
                    <path d="M33 6H3M8 1.5 2.5 6 8 10.5" />
                  )}
                </svg>
                {flow.arrows[k - 1].note.length > 0 && (
                  <span className="flow-arrow-note">{flow.arrows[k - 1].note.join(" ")}</span>
                )}
              </li>
            )}
            <li className="flow-node">
              <strong>{node.title}</strong>
              {node.captions.length > 0 && <span>{node.captions.join(" ")}</span>}
            </li>
          </Fragment>
        ))}
      </ol>
    </figure>
  );
}

const STROKES = /([─│┌┐└┘├┤┬┴┼═╧╪╤║●]+|[▼▲►◄→←]+)/;

/** Un schéma en caractères de cadre : police et interligne qui font se rejoindre les traits. */
export function Diagram({ source }: { source: string }) {
  return (
    <figure className="schema schema-art">
      <figcaption className="schema-head">Schéma</figcaption>
      <pre tabIndex={0}>
        {source
          .replace(/\s+$/, "")
          .split(STROKES)
          .map((part, k) =>
            k % 2 === 0 ? (
              part
            ) : (
              <span key={k} className={/[▼▲►◄→←]/.test(part) ? "art-arrow" : "art-line"}>
                {part}
              </span>
            ),
          )}
      </pre>
    </figure>
  );
}

/** Un schéma dessiné avec Excalidraw (SVG exporté dans /schemas/) : clic pour l'ouvrir en grand. */
export function Drawing({ src, alt }: { src: string; alt: string }) {
  return (
    <figure className="schema schema-dessin">
      <figcaption className="schema-head">Schéma</figcaption>
      <a href={src} target="_blank" rel="noopener" title="Ouvrir le schéma en grand">
        {/* eslint-disable-next-line @next/next/no-img-element -- SVG statique, sans optimisation d'image */}
        <img src={src} alt={alt} loading="lazy" decoding="async" />
      </a>
      {alt && <p className="schema-legende">{alt}</p>}
    </figure>
  );
}
