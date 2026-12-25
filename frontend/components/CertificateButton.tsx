"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { issueCertificateAction } from "@/app/actions";

/** Délivre le certificat d'un cours validé, puis ouvre sa page. */
export function CertificateButton({ courseId }: { courseId: string }) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);

  return (
    <>
      <button
        type="button"
        className="pill"
        disabled={pending}
        onClick={() =>
          startTransition(async () => {
            setError(null);
            const result = await issueCertificateAction(courseId);
            if (result.ok) router.push(`/certificat/${result.data.id}`);
            else setError(typeof result.detail === "string" ? result.detail : "Impossible pour le moment, réessaie.");
          })
        }
      >
        {pending ? "Création…" : "Obtenir mon certificat"}
      </button>
      {error && (
        <span role="alert" className="form-error">
          {error}
        </span>
      )}
    </>
  );
}
