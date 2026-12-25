"use client";

import { useCallback, useEffect, useMemo, useRef, useState, useTransition } from "react";
import {
  proposeContentAction,
  readContentFileAction,
  scaffoldChapterAction,
  validateContentAction,
} from "@/app/actions";
import type { ContentChanges, ContentProposal, ContentTree, ContentValidation } from "@/lib/types";

const BASKET_KEY = "pipeline:backoffice:panier:v1";

function loadBasket(): ContentChanges {
  try {
    const raw = window.localStorage.getItem(BASKET_KEY);
    const value = raw ? (JSON.parse(raw) as unknown) : {};
    return value && typeof value === "object" ? (value as ContentChanges) : {};
  } catch {
    return {};
  }
}

const STEP_TEMPLATE = `---
title: Nouvelle étape
points: 20
checks:
  - name: "Ce qui doit être vrai"
    run: |-
      test -d .
hints:
  - Un indice utile.
---

Ce que l'élève doit faire, avec les commandes.
`;

type Props = { tree: ContentTree; canPropose: boolean; initialPath?: string };

export function ContentEditor({ tree, canPropose, initialPath }: Props) {
  const [basket, setBasket] = useState<ContentChanges>({});
  const [originals, setOriginals] = useState<Record<string, string | null>>({});
  const [selected, setSelected] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [validation, setValidation] = useState<ContentValidation | null>(null);
  const [validating, setValidating] = useState(false);
  const [proposal, setProposal] = useState<ContentProposal | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, startTransition] = useTransition();
  const ready = useRef(false);

  // Le panier survit à un rechargement de page (il ne quitte pas le navigateur)
  useEffect(() => {
    setBasket(loadBasket()); // eslint-disable-line react-hooks/set-state-in-effect -- valeur propre au navigateur
    ready.current = true;
  }, []);
  useEffect(() => {
    if (!ready.current) return;
    try {
      window.localStorage.setItem(BASKET_KEY, JSON.stringify(basket));
    } catch {
      // stockage indisponible : le panier vit le temps de la page
    }
  }, [basket]);

  // Validation en direct de tout le panier, 700 ms après la dernière frappe
  useEffect(() => {
    if (Object.keys(basket).length === 0) {
      setValidation(null); // eslint-disable-line react-hooks/set-state-in-effect -- remise à zéro
      return;
    }
    setValidating(true);
    const timer = setTimeout(async () => {
      const result = await validateContentAction(basket);
      setValidating(false);
      setValidation(result.ok ? result.data : { ok: false, errors: ["Validation impossible pour le moment."] });
    }, 700);
    return () => clearTimeout(timer);
  }, [basket]);

  const allPaths = useMemo(() => {
    const paths = new Set(tree.files.map((f) => f.path));
    Object.keys(basket).forEach((p) => paths.add(p));
    return [...paths].sort();
  }, [tree.files, basket]);

  const open = useCallback(
    async (path: string) => {
      setSelected(path);
      setError(null);
      if (path in originals || path in basket) return;
      setLoading(true);
      const result = await readContentFileAction(path);
      setLoading(false);
      setOriginals((o) => ({ ...o, [path]: result?.content ?? null }));
    },
    [originals, basket],
  );

  // Ouverture directe d'un fichier (lien « Améliorer l'étape » de l'analyse pédagogique)
  const opened = useRef(false);
  useEffect(() => {
    if (opened.current || !initialPath || !tree.files.some((f) => f.path === initialPath)) return;
    opened.current = true;
    void open(initialPath);
  }, [initialPath, open, tree.files]);

  const current = selected === null ? "" : (basket[selected] ?? originals[selected] ?? "");
  const deleted = selected !== null && selected in basket && basket[selected] === null;
  const modified = (path: string) => path in basket;

  const edit = (value: string) => {
    if (selected === null) return;
    setBasket((b) => {
      const next = { ...b };
      if (originals[selected] !== undefined && value === originals[selected]) delete next[selected];
      else next[selected] = value;
      return next;
    });
  };

  const revert = (path: string) =>
    setBasket((b) => {
      const next = { ...b };
      delete next[path];
      return next;
    });

  const addStep = (chapterBase: string) => {
    const existing = allPaths.filter((p) => p.startsWith(`${chapterBase}/steps/`)).length;
    const path = `${chapterBase}/steps/${String(existing + 1).padStart(2, "0")}-nouvelle-etape.md`;
    setBasket((b) => ({ ...b, [path]: STEP_TEMPLATE }));
    setOriginals((o) => ({ ...o, [path]: null }));
    setSelected(path);
  };

  const scaffold = (form: HTMLFormElement) => {
    const data = new FormData(form);
    const [courseId, moduleIndex] = String(data.get("module")).split(":");
    startTransition(async () => {
      setError(null);
      const result = await scaffoldChapterAction({
        course_id: courseId,
        module_index: Number(moduleIndex),
        chapter_id: String(data.get("chapter_id")).trim(),
        title: String(data.get("title")).trim(),
      });
      if (!result.ok) {
        setError(typeof result.detail === "string" ? result.detail : "Création impossible.");
        return;
      }
      const files = result.data;
      // course.yaml modifié : on garde l'original pour pouvoir annuler
      const courseYaml = `${courseId}/course.yaml`;
      if (!(courseYaml in originals)) {
        const original = await readContentFileAction(courseYaml);
        setOriginals((o) => ({ ...o, [courseYaml]: original?.content ?? null }));
      }
      setOriginals((o) => ({ ...Object.fromEntries(Object.keys(files).filter((p) => p !== courseYaml).map((p) => [p, null])), ...o }));
      setBasket((b) => ({ ...b, ...files }));
      setSelected(Object.keys(files).find((p) => p.endsWith("chapter.yaml")) ?? null);
      form.reset();
    });
  };

  const propose = (form: HTMLFormElement) => {
    const data = new FormData(form);
    startTransition(async () => {
      setError(null);
      const result = await proposeContentAction({
        title: String(data.get("title")).trim(),
        description: String(data.get("description")).trim(),
        changes: basket,
      });
      if (result.ok) {
        setProposal(result.data);
        setBasket({});
        setOriginals({});
        setSelected(null);
        form.reset();
      } else {
        const detail = result.detail as { errors?: string[] } | string | undefined;
        setError(typeof detail === "string" ? detail : (detail?.errors?.join(" · ") ?? "Envoi refusé."));
      }
    });
  };

  const basketPaths = Object.keys(basket).sort();

  return (
    <div className="content-editor">
      <aside className="content-tree" aria-label="Fichiers des cours">
        <button type="button" className={`tree-file ${selected === "glossaire.yaml" ? "is-selected" : ""}`} onClick={() => open("glossaire.yaml")}>
          glossaire.yaml {modified("glossaire.yaml") && <span className="tree-dot" aria-label="modifié" />}
        </button>
        {tree.courses.map((course) => (
          <details key={course.id} className="tree-course" open={selected?.startsWith(`${course.id}/`)}>
            <summary>{course.title}</summary>
            <button type="button" className={`tree-file ${selected === `${course.id}/course.yaml` ? "is-selected" : ""}`} onClick={() => open(`${course.id}/course.yaml`)}>
              course.yaml {modified(`${course.id}/course.yaml`) && <span className="tree-dot" aria-label="modifié" />}
            </button>
            {course.modules.map((module) => (
              <div key={module.index} className="tree-module">
                <p className="tree-module-title">
                  Module {module.number} · {module.title}
                </p>
                {module.chapters.map((chapter) => {
                  const base = `${course.id}/chapters/${chapter.id}`;
                  const files = allPaths.filter((p) => p.startsWith(`${base}/`));
                  return (
                    <details key={chapter.id} className="tree-chapter" open={selected?.startsWith(`${base}/`)}>
                      <summary>
                        {String(chapter.number).padStart(2, "0")} · {chapter.title}
                        {files.some(modified) && <span className="tree-dot" aria-label="modifié" />}
                      </summary>
                      {files.map((path) => (
                        <button key={path} type="button" className={`tree-file ${selected === path ? "is-selected" : ""}`} onClick={() => open(path)}>
                          {path.slice(base.length + 1)} {modified(path) && <span className="tree-dot" aria-label="modifié" />}
                        </button>
                      ))}
                      <button type="button" className="tree-add" onClick={() => addStep(base)}>
                        + Nouvelle étape
                      </button>
                    </details>
                  );
                })}
              </div>
            ))}
          </details>
        ))}
        {/* Fichiers créés dans le panier qui ne sont rattachés à aucun chapitre connu */}
        {basketPaths
          .filter((p) => !tree.files.some((f) => f.path === p) && !tree.courses.some((c) => c.modules.some((m) => m.chapters.some((ch) => p.startsWith(`${c.id}/chapters/${ch.id}/`)))))
          .map((path) => (
            <button key={path} type="button" className={`tree-file is-new ${selected === path ? "is-selected" : ""}`} onClick={() => setSelected(path)}>
              {path} <span className="tree-dot" aria-label="nouveau" />
            </button>
          ))}

        <details className="tree-new">
          <summary>+ Nouveau chapitre</summary>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              scaffold(e.currentTarget);
            }}
          >
            <label>
              Module
              <select name="module" required>
                {tree.courses.flatMap((c) =>
                  c.modules.map((m) => (
                    <option key={`${c.id}:${m.index}`} value={`${c.id}:${m.index}`}>
                      {c.title.split(" - ")[0]} · {m.title}
                    </option>
                  )),
                )}
              </select>
            </label>
            <label>
              Identifiant
              <input name="chapter_id" required pattern="\d{2}-[a-z0-9-]{2,60}" placeholder="11-cron-et-timers" />
            </label>
            <label>
              Titre
              <input name="title" required maxLength={150} placeholder="Cron et timers systemd" />
            </label>
            <button type="submit" className="pill pill-sm" disabled={pending}>
              Créer dans le panier
            </button>
          </form>
        </details>
      </aside>

      <section className="content-main">
        {selected === null ? (
          <div className="content-empty">
            <p>Choisis un fichier à gauche, ou crée un chapitre.</p>
            <p className="muted">
              Format : <code>docs/format-cours.md</code>. Les modifications restent dans ton navigateur tant que tu ne les
              envoies pas.
            </p>
          </div>
        ) : (
          <>
            <div className="content-file-head">
              <code>courses/{selected}</code>
              <span className="content-file-actions">
                {modified(selected) && (
                  <button type="button" className="pill pill-sm pill-ghost" onClick={() => revert(selected)}>
                    Annuler les modifications
                  </button>
                )}
                {!deleted && originals[selected] !== null && originals[selected] !== undefined && (
                  <button
                    type="button"
                    className="pill pill-sm pill-ghost"
                    onClick={() => {
                      if (window.confirm(`Supprimer courses/${selected} dans la proposition ?`)) setBasket((b) => ({ ...b, [selected]: null }));
                    }}
                  >
                    Supprimer le fichier
                  </button>
                )}
              </span>
            </div>
            {deleted ? (
              <p className="callout callout-warn">Ce fichier sera supprimé par la proposition.</p>
            ) : loading ? (
              <p className="muted">Chargement…</p>
            ) : (
              <textarea
                className="content-textarea"
                value={current}
                spellCheck={selected.endsWith(".md")}
                aria-label={`Contenu de ${selected}`}
                onChange={(e) => edit(e.target.value)}
                onKeyDown={(e) => {
                  // Tab insère deux espaces (indentation YAML) au lieu de quitter le champ
                  if (e.key !== "Tab" || e.shiftKey) return;
                  e.preventDefault();
                  const el = e.currentTarget;
                  const { selectionStart: start, selectionEnd: end } = el;
                  edit(`${el.value.slice(0, start)}  ${el.value.slice(end)}`);
                  requestAnimationFrame(() => el.setSelectionRange(start + 2, start + 2));
                }}
              />
            )}
          </>
        )}
      </section>

      <aside className="content-basket" aria-label="Panier de modifications">
        <h2>
          Panier <span className="badge">{basketPaths.length}</span>
        </h2>
        {basketPaths.length === 0 ? (
          <p className="muted">Aucune modification en attente.</p>
        ) : (
          <ul>
            {basketPaths.map((path) => (
              <li key={path}>
                <button type="button" className="tree-file" onClick={() => setSelected(path)}>
                  {basket[path] === null ? "🗑 " : originals[path] === null ? "＋ " : "✎ "}
                  {path}
                </button>
              </li>
            ))}
          </ul>
        )}

        {basketPaths.length > 0 && (
          <div className={`content-validation ${validation?.ok ? "is-ok" : validation ? "is-ko" : ""}`} role="status">
            {validating ? (
              <p>Validation…</p>
            ) : validation?.ok ? (
              <p>✔ {validation.summary}</p>
            ) : validation ? (
              <ul>
                {validation.errors.map((e) => (
                  <li key={e}>✘ {e}</li>
                ))}
              </ul>
            ) : null}
          </div>
        )}

        {basketPaths.length > 0 && (
          <form
            className="content-propose"
            onSubmit={(e) => {
              e.preventDefault();
              propose(e.currentTarget);
            }}
          >
            <label>
              Titre de la proposition
              <input name="title" required minLength={5} maxLength={150} placeholder="Précise la théorie du chapitre 3" />
            </label>
            <label>
              Description (facultative)
              <textarea name="description" rows={3} maxLength={5000} />
            </label>
            <button type="submit" className="pill" disabled={!canPropose || pending || validating || !validation?.ok}>
              {pending ? "Envoi…" : "Proposer (pull request)"}
            </button>
            {!canPropose && <p className="muted">Envoi désactivé : GITHUB_CONTENT_TOKEN manquant.</p>}
          </form>
        )}

        {error && (
          <p role="alert" className="form-error">
            {error}
          </p>
        )}
        {proposal && (
          <p role="status" className="form-success">
            Proposition envoyée :{" "}
            <a href={proposal.pr_url} target="_blank" rel="noopener noreferrer">
              pull request #{proposal.pr_number}
            </a>
            . La CI et le banc d&apos;essai la vérifient.
          </p>
        )}
      </aside>
    </div>
  );
}
