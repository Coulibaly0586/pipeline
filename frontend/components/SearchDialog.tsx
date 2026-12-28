"use client";

import { useRouter } from "next/navigation";
import { useEffect, useId, useRef, useState, useTransition } from "react";
import { searchAction } from "@/app/actions";
import type { SearchHit } from "@/lib/types";
import { Icon, type IconName } from "./Icon";

const KIND: Record<SearchHit["kind"], { label: string; icon: IconName }> = {
  chapitre: { label: "Chapitre", icon: "book" },
  essentiel: { label: "Théorie", icon: "info" },
  etape: { label: "Pratique", icon: "terminal" },
  article: { label: "Blog", icon: "pencil" },
};

const SUGGESTIONS = ["multi-stage", "docker history", "cache", "entrypoint", "ARG ENV"];

function hrefOf(hit: SearchHit) {
  if (hit.kind === "article") return `/blog/${hit.chapter_id}`;
  return `/cours/${hit.course_id}/${hit.chapter_id}${hit.anchor ? `#${hit.anchor}` : ""}`;
}

/** Recherche dans tous les cours : Ctrl+K (ou ⌘K), « / », ou le bouton de l'en-tête. */
export function SearchDialog() {
  const router = useRouter();
  const dialogRef = useRef<HTMLDialogElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const listId = useId();
  const [query, setQuery] = useState("");
  const [results, setHits] = useState<SearchHit[]>([]);
  const [active, setActive] = useState(0);
  const [lastSearch, setSearched] = useState("");
  const [pending, startTransition] = useTransition();
  // Moins de 2 caractères : on n'affiche rien, sans vider l'état dans un effet
  const tooShort = query.trim().length < 2;
  const hits = tooShort ? [] : results;
  const searched = tooShort ? "" : lastSearch;

  function open() {
    dialogRef.current?.showModal();
    requestAnimationFrame(() => inputRef.current?.select());
  }

  function close() {
    dialogRef.current?.close();
  }

  // Raccourcis clavier globaux
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const typing = (event.target as HTMLElement)?.closest("input, textarea, [contenteditable]");
      if ((event.key === "k" && (event.ctrlKey || event.metaKey)) || (event.key === "/" && !typing)) {
        event.preventDefault();
        open();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  // Recherche avec un léger délai pendant la frappe
  useEffect(() => {
    const value = query.trim();
    if (value.length < 2) return;
    const timer = setTimeout(() => {
      startTransition(async () => {
        setHits(await searchAction(value));
        setSearched(value);
        setActive(0);
      });
    }, 150);
    return () => clearTimeout(timer);
  }, [query]);

  function go(hit: SearchHit) {
    close();
    router.push(hrefOf(hit));
  }

  function onKeyDown(event: React.KeyboardEvent) {
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActive((i) => Math.min(i + 1, hits.length - 1));
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActive((i) => Math.max(i - 1, 0));
    } else if (event.key === "Enter" && hits[active]) {
      event.preventDefault();
      go(hits[active]);
    }
  }

  return (
    <>
      {/* Le nom accessible reprend le texte visible (commande vocale « cliquer sur Rechercher ») */}
      <button type="button" className="search-trigger" onClick={open} title="Rechercher dans les cours (Ctrl K)">
        <Icon name="search" size={16} />
        <span className="search-trigger-label">Rechercher…</span>
        <kbd aria-hidden>Ctrl K</kbd>
      </button>

      <dialog
        ref={dialogRef}
        className="search-dialog"
        aria-label="Rechercher dans les cours"
        onClick={(event) => event.target === dialogRef.current && close()}
      >
        <div className="search-box">
          <div className="search-input-row">
            <Icon name="search" size={18} />
            <input
              ref={inputRef}
              type="search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              onKeyDown={onKeyDown}
              placeholder="Une notion, une commande… (ex. docker history)"
              role="combobox"
              aria-expanded={hits.length > 0}
              aria-controls={listId}
              aria-activedescendant={hits[active] ? `${listId}-${active}` : undefined}
              autoComplete="off"
              spellCheck={false}
            />
            <button type="button" className="search-close" onClick={close} aria-label="Fermer">
              <kbd>Échap</kbd>
            </button>
          </div>

          <div className="search-results">
            {query.trim().length < 2 ? (
              <div className="search-empty">
                <p>Essaie :</p>
                <div className="search-suggestions">
                  {SUGGESTIONS.map((s) => (
                    <button key={s} type="button" onClick={() => setQuery(s)}>
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            ) : hits.length === 0 && !pending && searched ? (
              <p className="search-empty">Aucun résultat pour « {searched} ».</p>
            ) : (
              <ul id={listId} role="listbox">
                {hits.map((hit, index) => (
                  <li
                    key={`${hit.chapter_id}-${hit.anchor}`}
                    id={`${listId}-${index}`}
                    role="option"
                    aria-selected={index === active}
                    className={index === active ? "is-active" : ""}
                    onMouseEnter={() => setActive(index)}
                    onClick={() => go(hit)}
                  >
                    <span className="search-kind">
                      <Icon name={KIND[hit.kind].icon} size={15} />
                    </span>
                    <span className="search-hit">
                      <span className="search-hit-title">{hit.title}</span>
                      <span className="search-hit-path">
                        {hit.kind === "article" ? (
                          <>Blog · {hit.course_title.split(" - ")[0]}</>
                        ) : (
                          <>
                            Ch. {String(hit.chapter_number).padStart(2, "0")} · {hit.chapter_title} ·{" "}
                            {KIND[hit.kind].label}
                          </>
                        )}
                      </span>
                      <span className="search-hit-snippet">{hit.snippet}</span>
                    </span>
                  </li>
                ))}
              </ul>
            )}
          </div>

          <div className="search-foot">
            <span>
              <kbd>↑</kbd> <kbd>↓</kbd> naviguer
            </span>
            <span>
              <kbd>Entrée</kbd> ouvrir
            </span>
            {pending && <span className="search-pending">Recherche…</span>}
          </div>
        </div>
      </dialog>
    </>
  );
}
