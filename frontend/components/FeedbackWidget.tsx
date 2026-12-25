"use client";

import { useState, useTransition } from "react";
import { sendFeedbackAction } from "@/app/actions";
import { useBrowserValue } from "@/lib/useBrowserValue";
import { Icon } from "./Icon";

type State = "idle" | "comment" | "sent";

/** « Ce chapitre t'a aidé ? » : un clic, et un commentaire facultatif si ce n'est pas le cas. */
export function FeedbackWidget({ courseId, chapterId }: { courseId: string; chapterId: string }) {
  const storageKey = `pipeline:avis:${courseId}/${chapterId}`;
  const [current, setState] = useState<State>("idle");
  const [helpful, setHelpful] = useState<boolean | null>(null);
  const [comment, setComment] = useState("");
  const [error, setError] = useState(false);
  const [pending, startTransition] = useTransition();

  // Déjà répondu depuis ce navigateur : on ne redemande pas
  const answered = useBrowserValue(() => {
    try {
      return localStorage.getItem(storageKey) !== null;
    } catch {
      return false;
    }
  }, false);
  const state: State = answered ? "sent" : current;

  function send(value: boolean, text = "") {
    setError(false);
    startTransition(async () => {
      const result = await sendFeedbackAction(courseId, chapterId, value, text);
      if (!result.ok) {
        setError(true);
        return;
      }
      try {
        localStorage.setItem(storageKey, value ? "oui" : "non");
      } catch {}
      setState("sent");
    });
  }

  if (state === "sent") {
    return (
      <div className="feedback is-sent" role="status">
        <Icon name="checkCircle" size={18} /> Merci pour ton avis, il sert à améliorer ce chapitre.
      </div>
    );
  }

  return (
    <div className="feedback">
      {state === "idle" ? (
        <>
          <span className="feedback-question">Ce chapitre t&apos;a aidé ?</span>
          <div className="feedback-buttons">
            <button type="button" disabled={pending} onClick={() => send(true)}>
              <Icon name="thumbUp" size={16} /> Oui
            </button>
            <button
              type="button"
              disabled={pending}
              onClick={() => {
                setHelpful(false);
                setState("comment");
              }}
            >
              <Icon name="thumbDown" size={16} /> Pas vraiment
            </button>
          </div>
        </>
      ) : (
        <form
          className="feedback-form"
          onSubmit={(event) => {
            event.preventDefault();
            send(helpful ?? false, comment);
          }}
        >
          <label htmlFor={`avis-${chapterId}`}>Qu&apos;est-ce qui manquait ou n&apos;était pas clair ? (facultatif)</label>
          <textarea
            id={`avis-${chapterId}`}
            value={comment}
            onChange={(event) => setComment(event.target.value)}
            maxLength={500}
            rows={3}
            placeholder="Ex. l'étape 3 ne fonctionne pas sur Ubuntu 24.04…"
          />
          <div className="feedback-buttons">
            <button type="submit" className="is-primary" disabled={pending}>
              {pending ? "Envoi…" : "Envoyer"}
            </button>
            <button type="button" onClick={() => setState("idle")}>
              Annuler
            </button>
            <span className="muted">{comment.length}/500</span>
          </div>
        </form>
      )}
      {error && <p className="error">Envoi impossible, réessaie dans un instant.</p>}
    </div>
  );
}
