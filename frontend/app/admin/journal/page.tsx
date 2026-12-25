import Link from "next/link";
import { notFound } from "next/navigation";
import { getAdminAudit } from "@/lib/api";
import { actionLabel, formatDateTime } from "@/lib/admin";

export const metadata = { title: "Journal d'audit" };

type Props = { searchParams: Promise<{ action?: string; page?: string }> };

const FILTERS = [
  { value: "", label: "Toutes les actions" },
  { value: "user", label: "Utilisateurs" },
  { value: "content", label: "Contenu" },
  { value: "certificate", label: "Certificats" },
  { value: "news", label: "Actualités" },
];

export default async function AdminAuditPage({ searchParams }: Props) {
  const { action = "", page = "1" } = await searchParams;
  const current = Math.max(1, Number(page) || 1);
  const data = await getAdminAudit({ action, page: current });
  if (!data) notFound();
  const link = (p: number) => `/admin/journal?${new URLSearchParams({ action, page: String(p) })}`;

  return (
    <>
      <h1>Journal d&apos;audit</h1>
      <p className="lead">Chaque action du backoffice : qui, quoi, sur quoi, quand. Rien ne s&apos;y efface.</p>
      <nav className="chips" aria-label="Filtrer le journal">
        {FILTERS.map((f) => (
          <Link
            key={f.value}
            href={`/admin/journal${f.value ? `?action=${f.value}` : ""}`}
            className="chip"
            aria-current={action === f.value ? "true" : undefined}
          >
            {f.label}
          </Link>
        ))}
      </nav>
      <div className="admin-table-wrap">
        <table className="admin-table">
          <thead>
            <tr>
              <th>Quand</th>
              <th>Qui</th>
              <th>Action</th>
              <th>Cible</th>
              <th>Détails</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((e) => (
              <tr key={e.id}>
                <td>
                  <time dateTime={e.at}>{formatDateTime(e.at)}</time>
                </td>
                <td>@{e.actor_login}</td>
                <td>{actionLabel(e.action)}</td>
                <td className="admin-break">{e.target}</td>
                <td className="admin-details">
                  {Object.keys(e.details).length > 0 ? <code>{JSON.stringify(e.details)}</code> : "-"}
                </td>
              </tr>
            ))}
            {data.items.length === 0 && (
              <tr>
                <td colSpan={5} className="muted">
                  Aucune action.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
      {data.pages > 1 && (
        <nav className="admin-pagination" aria-label="Pages">
          {current > 1 && <Link href={link(current - 1)}>← Plus récentes</Link>}
          <span>
            Page {current} / {data.pages}
          </span>
          {current < data.pages && <Link href={link(current + 1)}>Plus anciennes →</Link>}
        </nav>
      )}
    </>
  );
}
