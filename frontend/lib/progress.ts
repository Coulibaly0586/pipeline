"use client";

// Progression de l'élève : étapes faites, meilleur score et tentatives de quiz.
//  - non connecté : stockée dans le navigateur (localStorage) ;
//  - connecté     : chargée depuis le serveur, chaque changement y est enregistré.
// Les composants utilisent les mêmes fonctions dans les deux cas.
import { useSyncExternalStore } from "react";
import { importProgressAction, setStepDoneAction } from "@/app/actions";

export type ChapterProgress = {
  steps: string[];
  verified: string[]; // validées par `pipeline check` (compte connecté)
  bestQuiz: number | null;
  attempts24h: number;
};
export type ProgressStore = Record<string, ChapterProgress>; // clé : "<cours>/<chapitre>"

const KEY = "pipeline:progress:v1";
const EMPTY: ProgressStore = {};
const listeners = new Set<() => void>();
let cache: ProgressStore | null = null;
let serverMode = false;
let lastServer: ProgressStore | null = null; // dernières données reçues du rendu serveur

function readLocal(): ProgressStore {
  try {
    return JSON.parse(window.localStorage.getItem(KEY) ?? "{}") as ProgressStore;
  } catch {
    return {}; // navigation privée, stockage bloqué ou JSON abîmé
  }
}

function read(): ProgressStore {
  if (!cache) cache = serverMode ? {} : readLocal();
  return cache;
}

function emit(next: ProgressStore) {
  cache = next;
  if (!serverMode) {
    try {
      window.localStorage.setItem(KEY, JSON.stringify(next));
    } catch {
      // stockage indisponible : la progression vit le temps de la page
    }
  }
  listeners.forEach((listener) => listener());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  const onStorage = (event: StorageEvent) => {
    if (event.key !== KEY || serverMode) return;
    cache = null; // un autre onglet a modifié la progression
    listener();
  };
  window.addEventListener("storage", onStorage);
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", onStorage);
  };
}

export function useProgress(): ProgressStore {
  return useSyncExternalStore(subscribe, read, () => EMPTY);
}

const key = (courseId: string, chapterId: string) => `${courseId}/${chapterId}`;

export function chapterProgress(store: ProgressStore, courseId: string, chapterId: string): ChapterProgress {
  // Partial : les entrées enregistrées par une ancienne version n'ont pas tous les champs
  const saved = store[key(courseId, chapterId)] as Partial<ChapterProgress> | undefined;
  return { steps: [], verified: [], bestQuiz: null, attempts24h: 0, ...saved };
}

function update(courseId: string, chapterId: string, change: (p: ChapterProgress) => ChapterProgress) {
  const store = read();
  emit({ ...store, [key(courseId, chapterId)]: change(chapterProgress(store, courseId, chapterId)) });
}

/** Appelé une fois par page : bascule en mode serveur si l'élève est connecté. */
export function initProgress(server: ProgressStore | null) {
  // Côté serveur, ce module est partagé par TOUTES les requêtes : y stocker la
  // progression d'un élève la rendrait visible par un autre. Navigateur uniquement.
  if (typeof window === "undefined") return;
  if (server === null) {
    if (serverMode) cache = null; // déconnexion : retour au navigateur
    serverMode = false;
    return;
  }
  serverMode = true;
  // Un nouveau rendu avec les MÊMES données serveur ne doit pas écraser la
  // progression relue depuis (étapes validées entre-temps par pipeline check).
  if (server !== lastServer) cache = server;
  lastServer = server;
}

/**
 * Remplace la progression par celle relue sur le serveur (mode connecté).
 * Renvoie les étapes nouvellement validées par `pipeline check`, sous la
 * forme « cours/chapitre/étape », pour pouvoir les annoncer.
 */
export function applyServerProgress(next: ProgressStore): string[] {
  if (!serverMode) return [];
  const before = read();
  const fresh: string[] = [];
  for (const [chapterKey, progress] of Object.entries(next)) {
    const known = new Set(before[chapterKey]?.verified ?? []);
    for (const stepId of progress.verified) if (!known.has(stepId)) fresh.push(`${chapterKey}/${stepId}`);
  }
  if (JSON.stringify(before) !== JSON.stringify(next)) emit(next);
  return fresh;
}

/** Envoie au serveur la progression faite avant la connexion, puis l'efface du navigateur. */
export async function importLocalProgress() {
  const local = readLocal();
  const items = Object.entries(local)
    .filter(([, p]) => p.steps?.length)
    .map(([k, p]) => {
      const [course_id, chapter_id] = k.split("/");
      return { course_id, chapter_id, steps: p.steps };
    });
  if (items.length === 0) return;
  if ((await importProgressAction(items)).ok) {
    try {
      window.localStorage.removeItem(KEY);
    } catch {}
    for (const item of items) {
      update(item.course_id, item.chapter_id, (p) => ({
        ...p,
        steps: [...new Set([...p.steps, ...item.steps])],
      }));
    }
  }
}

export async function toggleStep(courseId: string, chapterId: string, stepId: string) {
  const wasDone = chapterProgress(read(), courseId, chapterId).steps.includes(stepId);
  const apply = (done: boolean) =>
    update(courseId, chapterId, (p) => ({
      ...p,
      steps: done ? [...new Set([...p.steps, stepId])] : p.steps.filter((id) => id !== stepId),
    }));

  apply(!wasDone); // affichage immédiat (mise à jour « optimiste »)
  if (serverMode && !(await setStepDoneAction(courseId, chapterId, stepId, !wasDone)).ok) {
    apply(wasDone); // le serveur a refusé : on revient en arrière
  }
}

export function recordQuizAttempt(courseId: string, chapterId: string) {
  update(courseId, chapterId, (p) => ({ ...p, attempts24h: p.attempts24h + 1 }));
}

export function recordQuizScore(courseId: string, chapterId: string, score: number) {
  update(courseId, chapterId, (p) =>
    p.bestQuiz !== null && p.bestQuiz >= score ? p : { ...p, bestQuiz: score },
  );
}
