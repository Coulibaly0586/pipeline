import dockerfile from "highlight.js/lib/languages/dockerfile";
import { common } from "lowlight";
import { Children, cloneElement, isValidElement } from "react";
import ReactMarkdown from "react-markdown";
import rehypeHighlight from "rehype-highlight";
import remarkGfm from "remark-gfm";
import { rehypeCodeTabs, rehypeGlossary } from "@/lib/rehype";
import type { GlossaryTerm } from "@/lib/types";
import { isDiagram, parseFlow, parseTree } from "@/lib/schema";
import { CodeBlock } from "./CodeBlock";
import { CodeTabs } from "./CodeTabs";
import { Icon } from "./Icon";
import { Diagram, Drawing, FileTree, FlowDiagram } from "./Schema";

// Coloration syntaxique au rendu serveur : aucun JavaScript envoyé au navigateur pour ça.
const highlight: [typeof rehypeHighlight, Parameters<typeof rehypeHighlight>[0]] = [
  rehypeHighlight,
  { languages: { ...common, dockerfile }, detect: false },
];

function textOf(node: React.ReactNode): string {
  if (typeof node === "string" || typeof node === "number") return String(node);
  if (Array.isArray(node)) return node.map(textOf).join("");
  if (isValidElement<{ children?: React.ReactNode }>(node)) return textOf(node.props.children);
  return "";
}

const WARNING = /^\s*⚠️\s*/;

/** Retire le ⚠️ du début du texte : l'icône de l'encadré le remplace. */
function stripWarning(node: React.ReactNode): [React.ReactNode, boolean] {
  if (typeof node === "string") return WARNING.test(node) ? [node.replace(WARNING, ""), true] : [node, false];
  if (Array.isArray(node)) {
    let done = false;
    const out = node.map((child) => {
      if (done) return child;
      const [next, found] = stripWarning(child);
      done = found || textOf(child).trim() !== "";
      return next;
    });
    return [out, done];
  }
  if (isValidElement<{ children?: React.ReactNode }>(node)) {
    const [inner, found] = stripWarning(node.props.children);
    return [found ? cloneElement(node, undefined, inner) : node, found];
  }
  return [node, false];
}

/**
 * Un bloc de code sans langage peut être une arborescence ou un schéma en texte : on l'affiche
 * comme tel (plus lisible qu'en code). Sinon, bloc de code normal, avec son bouton « Copier ».
 */
function Pre({ children }: { children: React.ReactNode }) {
  const code = Children.toArray(children)[0];
  const className = isValidElement<{ className?: string }>(code) ? (code.props.className ?? "") : "";
  const language = /language-([\w-]+)/.exec(className)?.[1] ?? null;
  if (!language) {
    const text = textOf(children);
    const tree = parseTree(text);
    if (tree) return <FileTree nodes={tree} />;
    const flow = parseFlow(text);
    if (flow) return <FlowDiagram flow={flow} />;
    if (isDiagram(text)) return <Diagram source={text} />;
  }
  return <CodeBlock language={language}>{children}</CodeBlock>;
}

/** Une citation Markdown qui commence par ⚠️ devient un encadré « attention », sinon une note. */
function Callout({ children }: { children: React.ReactNode }) {
  const warning = WARNING.test(textOf(Children.toArray(children)));
  const content = warning ? stripWarning(Children.toArray(children))[0] : children;
  return (
    <aside className={`md-callout ${warning ? "is-warning" : "is-note"}`}>
      <Icon name={warning ? "alert" : "info"} size={18} className="md-callout-icon" />
      <div>{content}</div>
    </aside>
  );
}

type Props = {
  children: string;
  // Glossaire : la 1re apparition de chaque terme est soulignée (une fois par page grâce à `seen`)
  glossary?: GlossaryTerm[];
  seen?: Set<string>;
};

export function Markdown({ children, glossary, seen }: Props) {
  const rehypePlugins: NonNullable<Parameters<typeof ReactMarkdown>[0]["rehypePlugins"]> = [
    highlight,
    rehypeCodeTabs,
  ];
  if (glossary?.length) rehypePlugins.push([rehypeGlossary, { terms: glossary, seen: seen ?? new Set() }]);

  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      rehypePlugins={rehypePlugins}
      components={{
        pre: ({ children }) => <Pre>{children}</Pre>,
        blockquote: ({ children }) => <Callout>{children}</Callout>,
        // Une image seule dans son paragraphe est un schéma dessiné (Excalidraw, dans /schemas/)
        p: ({ node, children, ...props }) => {
          const only = node?.children.length === 1 ? node.children[0] : null;
          if (only?.type === "element" && only.tagName === "img") {
            const { src, alt } = only.properties as { src?: string; alt?: string };
            if (typeof src === "string") return <Drawing src={src} alt={alt ?? ""} />;
          }
          return <p {...props}>{children}</p>;
        },
        div: ({ node, children, ...props }) => {
          const labels = node?.properties?.dataLabels;
          if (typeof labels === "string") {
            return <CodeTabs labels={JSON.parse(labels) as string[]}>{children}</CodeTabs>;
          }
          return <div {...props}>{children}</div>;
        },
        table: ({ children }) => (
          <div className="table-wrap">
            <table>{children}</table>
          </div>
        ),
      }}
    >
      {children}
    </ReactMarkdown>
  );
}
