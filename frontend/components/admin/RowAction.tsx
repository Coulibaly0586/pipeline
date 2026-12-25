"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { fetchNewsAction, revokeCertificateAction, setNewsHiddenAction } from "@/app/actions";
import type { ApiResult } from "@/lib/types";

// Une action d'une ligne de tableau. Les actions sont listées ici (et non passées en
// fonction) : un composant serveur ne peut pas transmettre de fonction à un composant client.
type Kind = "revoke-certificate" | "hide-news" | "show-news" | "fetch-news";

const ACTIONS: Record<Kind, (id: string) => Promise<ApiResult<unknown>>> = {
  "revoke-certificate": (id) => revokeCertificateAction(id),
  "hide-news": (id) => setNewsHiddenAction(Number(id), true),
  "show-news": (id) => setNewsHiddenAction(Number(id), false),
  "fetch-news": () => fetchNewsAction(),
};

type Props = { kind: Kind; id?: string; label: string; confirm?: string; danger?: boolean; done?: string };

export function RowAction({ kind, id = "", label, confirm, danger, done }: Props) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [state, setState] = useState<{ ok: boolean; text: string } | null>(null);

  return (
    <span className="row-action">
      <button
        type="button"
        className={`pill pill-sm ${danger ? "pill-danger" : "pill-ghost"}`}
        disabled={pending}
        onClick={() => {
          if (confirm && !window.confirm(confirm)) return;
          startTransition(async () => {
            const result = await ACTIONS[kind](id);
            if (result.ok) {
              setState(done ? { ok: true, text: done } : null);
              router.refresh();
            } else setState({ ok: false, text: typeof result.detail === "string" ? result.detail : "Refusé" });
          });
        }}
      >
        {pending ? "…" : label}
      </button>
      {state && (
        <span role={state.ok ? "status" : "alert"} className={state.ok ? "form-success" : "form-error"}>
          {state.text}
        </span>
      )}
    </span>
  );
}
