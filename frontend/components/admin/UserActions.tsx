"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { deleteUserAction, resetUserProgressAction, updateUserAction } from "@/app/actions";
import type { AdminUserRow, ApiResult, Role } from "@/lib/types";

const detail = (result: { ok: false; detail?: unknown }) =>
  typeof result.detail === "string" ? result.detail : "Action refusée par le serveur.";

export function UserActions({ user, self }: { user: AdminUserRow; self: boolean }) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);
  const [role, setRole] = useState<Role>(user.role);
  const [confirmLogin, setConfirmLogin] = useState("");
  const locked = self || user.role_locked;

  const run = (action: () => Promise<ApiResult<unknown>>, success: string, after?: () => void) =>
    startTransition(async () => {
      const result = await action();
      if (result.ok) {
        setMessage({ ok: true, text: success });
        after?.();
        router.refresh();
      } else setMessage({ ok: false, text: detail(result) });
    });

  return (
    <section className="card admin-section admin-actions">
      <h2>Actions</h2>
      {locked && (
        <p className="muted">
          {self
            ? "C'est ton compte : ton rôle et ta suspension se gèrent par un autre admin."
            : "Compte déclaré admin dans la configuration du serveur (ADMIN_GITHUB_IDS ou ADMIN_LOGINS) : toujours admin, jamais suspendu."}
        </p>
      )}

      <div className="admin-action-row">
        <label>
          Rôle
          <select value={role} onChange={(e) => setRole(e.target.value as Role)} disabled={locked || pending}>
            <option value="eleve">Élève</option>
            <option value="editeur">Éditeur (contenu des cours)</option>
            <option value="admin">Admin (tout le backoffice)</option>
          </select>
        </label>
        <button
          type="button"
          className="pill"
          disabled={locked || pending || role === user.role}
          onClick={() => run(() => updateUserAction(user.id, { role }), "Rôle mis à jour.")}
        >
          Enregistrer le rôle
        </button>
      </div>

      <div className="admin-action-row">
        <p>
          {user.suspended
            ? "Ce compte est suspendu : il ne peut plus se connecter."
            : "Suspendre coupe ses sessions et bloque la connexion, sans rien effacer."}
        </p>
        <button
          type="button"
          className={`pill ${user.suspended ? "" : "pill-danger"}`}
          disabled={locked || pending}
          onClick={() =>
            run(
              () => updateUserAction(user.id, { suspended: !user.suspended }),
              user.suspended ? "Compte réactivé." : "Compte suspendu.",
            )
          }
        >
          {user.suspended ? "Réactiver le compte" : "Suspendre le compte"}
        </button>
      </div>

      <div className="admin-action-row">
        <p>Remettre la progression à zéro : étapes et quiz effacés, certificats conservés.</p>
        <button
          type="button"
          className="pill pill-ghost"
          disabled={pending || (user.steps === 0 && user.quiz_attempts === 0)}
          onClick={() => {
            if (window.confirm(`Effacer toute la progression de @${user.login} ?`))
              run(() => resetUserProgressAction(user.id), "Progression remise à zéro.");
          }}
        >
          Remettre à zéro
        </button>
      </div>

      {!locked && (
        <div className="admin-action-row admin-danger-zone">
          <label>
            Supprimer définitivement le compte et toutes ses données. Tape <strong>{user.login}</strong> pour confirmer.
            <input value={confirmLogin} onChange={(e) => setConfirmLogin(e.target.value)} autoComplete="off" />
          </label>
          <button
            type="button"
            className="pill pill-danger"
            disabled={pending || confirmLogin !== user.login}
            onClick={() =>
              run(() => deleteUserAction(user.id), "Compte supprimé.", () => router.push("/admin/utilisateurs"))
            }
          >
            Supprimer le compte
          </button>
        </div>
      )}

      {message && (
        <p role={message.ok ? "status" : "alert"} className={message.ok ? "form-success" : "form-error"}>
          {message.text}
        </p>
      )}
    </section>
  );
}
