import Link from "next/link";
import { notFound } from "next/navigation";
import { getContentProposals } from "@/lib/api";
import { formatDateTime } from "@/lib/admin";

export const metadata = { title: "Propositions de contenu" };

const STATES = {
  open: { label: "En relecture", className: "badge-info" },
  merged: { label: "Fusionnée", className: "badge-success" },
  closed: { label: "Fermée", className: "" },
  unknown: { label: "État inconnu", className: "" },
} as const;

export default async function ProposalsPage() {
  const proposals = await getContentProposals();
  if (!proposals) notFound();

  return (
    <>
      <h1>Propositions de contenu</h1>
      <p className="lead">
        Chaque proposition est une pull request : la CI valide le contenu, le banc d&apos;essai rejoue les cours,
        puis un humain fusionne. Le site se met à jour au déploiement suivant.{" "}
        <Link href="/admin/contenu">Nouvelle modification →</Link>
      </p>
      <ul className="admin-proposals">
        {proposals.map((p) => (
          <li key={p.id} className="card">
            <div className="section-head">
              <a href={p.pr_url} target="_blank" rel="noopener noreferrer">
                <strong>
                  #{p.pr_number} · {p.title}
                </strong>
              </a>
              <span className={`badge ${STATES[p.state].className}`}>{STATES[p.state].label}</span>
            </div>
            <p className="muted">
              par @{p.author_login} · {formatDateTime(p.created_at)} · {p.files.length} fichier
              {p.files.length > 1 ? "s" : ""}
            </p>
            <details>
              <summary>Fichiers</summary>
              <ul className="admin-files">
                {p.files.map((f) => (
                  <li key={f}>
                    <code>courses/{f}</code>
                  </li>
                ))}
              </ul>
            </details>
          </li>
        ))}
        {proposals.length === 0 && <li className="muted">Aucune proposition pour l&apos;instant.</li>}
      </ul>
    </>
  );
}
