import Link from "next/link";
import { redirect } from "next/navigation";
import { getAdminAudit, getAdminOverview, getContentStatus } from "@/lib/api";
import { actionLabel, formatDateTime } from "@/lib/admin";

export const metadata = { title: "Vue d'ensemble" };

export default async function AdminHome() {
  const overview = await getAdminOverview();
  if (!overview) redirect("/admin/contenu"); // éditeur : pas de vue d'ensemble
  const [audit, content] = await Promise.all([getAdminAudit({ page: 1 }), getContentStatus()]);

  const tiles: { label: string; value: number; href?: string; hint?: string }[] = [
    { label: "Utilisateurs", value: overview.users, href: "/admin/utilisateurs", hint: `${overview.active_7d} actifs sur 7 jours` },
    { label: "Équipe", value: overview.admins + overview.editors, href: "/admin/utilisateurs?role=editeur", hint: `${overview.admins} admin, ${overview.editors} éditeur(s)` },
    { label: "Comptes suspendus", value: overview.suspended, href: "/admin/utilisateurs" },
    { label: "Étapes faites", value: overview.steps_done, hint: `${overview.steps_verified} validées par pipeline check` },
    { label: "Tentatives de quiz", value: overview.quiz_attempts },
    { label: "Certificats délivrés", value: overview.certificates, href: "/admin/certificats" },
    { label: "Avis des élèves", value: overview.feedback, href: "/admin/avis" },
    { label: "Articles d'actualité", value: overview.news_items, href: "/admin/actualites" },
    { label: "Cours", value: overview.courses, href: "/admin/contenu", hint: `${overview.chapters} chapitres` },
    { label: "Propositions de contenu", value: overview.proposals, href: "/admin/propositions" },
  ];

  return (
    <>
      <h1>Vue d&apos;ensemble</h1>
      {content && !content.github_configured && (
        <p className="callout callout-warn">
          Les propositions de contenu sont désactivées : configure <code>GITHUB_CONTENT_TOKEN</code> (voir{" "}
          <code>docs/backoffice.md</code>).
        </p>
      )}
      <div className="admin-tiles">
        {tiles.map((tile) => {
          const body = (
            <>
              <span className="admin-tile-label">{tile.label}</span>
              <strong>{tile.value.toLocaleString("fr-FR")}</strong>
              {tile.hint && <span className="muted">{tile.hint}</span>}
            </>
          );
          return tile.href ? (
            <Link key={tile.label} href={tile.href} className="admin-tile">
              {body}
            </Link>
          ) : (
            <div key={tile.label} className="admin-tile">
              {body}
            </div>
          );
        })}
      </div>

      <section className="card admin-section">
        <div className="section-head">
          <h2>Dernières actions</h2>
          <Link href="/admin/journal" className="muted">
            Tout le journal →
          </Link>
        </div>
        {audit && audit.items.length > 0 ? (
          <ul className="admin-timeline">
            {audit.items.slice(0, 8).map((entry) => (
              <li key={entry.id}>
                <time dateTime={entry.at}>{formatDateTime(entry.at)}</time>
                <span>
                  <strong>@{entry.actor_login}</strong> · {actionLabel(entry.action)} · {entry.target}
                </span>
              </li>
            ))}
          </ul>
        ) : (
          <p className="muted">Aucune action pour l&apos;instant.</p>
        )}
      </section>
    </>
  );
}
