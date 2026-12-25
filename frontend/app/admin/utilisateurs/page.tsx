import Link from "next/link";
import { notFound } from "next/navigation";
import { getAdminUsers } from "@/lib/api";
import { formatDate, ROLE_LABELS } from "@/lib/admin";

export const metadata = { title: "Utilisateurs" };

type Props = { searchParams: Promise<{ q?: string; role?: string; page?: string }> };

export default async function AdminUsersPage({ searchParams }: Props) {
  const { q = "", role = "", page = "1" } = await searchParams;
  const current = Math.max(1, Number(page) || 1);
  const data = await getAdminUsers({ q, role, page: current });
  if (!data) notFound();
  const link = (p: number) => `/admin/utilisateurs?${new URLSearchParams({ q, role, page: String(p) })}`;

  return (
    <>
      <h1>Utilisateurs et rôles</h1>
      <form className="admin-filters" role="search">
        <label>
          <span className="sr-only">Rechercher</span>
          <input type="search" name="q" defaultValue={q} placeholder="Login ou nom" />
        </label>
        <label>
          <span className="sr-only">Rôle</span>
          <select name="role" defaultValue={role}>
            <option value="">Tous les rôles</option>
            <option value="eleve">Élèves</option>
            <option value="editeur">Éditeurs</option>
            <option value="admin">Admins</option>
          </select>
        </label>
        <button type="submit" className="pill">
          Filtrer
        </button>
      </form>
      <p className="muted">
        {data.total} utilisateur{data.total > 1 ? "s" : ""}
      </p>

      <div className="admin-table-wrap">
        <table className="admin-table">
          <thead>
            <tr>
              <th>Utilisateur</th>
              <th>Rôle</th>
              <th>Étapes</th>
              <th>Quiz</th>
              <th>Certificats</th>
              <th>Dernière activité</th>
              <th>Inscrit le</th>
            </tr>
          </thead>
          <tbody>
            {data.items.map((u) => (
              <tr key={u.id} className={u.suspended ? "is-suspended" : ""}>
                <td>
                  <Link href={`/admin/utilisateurs/${u.id}`} className="admin-user">
                    {u.avatar_url ? (
                      // eslint-disable-next-line @next/next/no-img-element
                      <img src={u.avatar_url} alt="" width={28} height={28} />
                    ) : (
                      <span className="avatar-fallback" aria-hidden>
                        {u.login.slice(0, 1).toUpperCase()}
                      </span>
                    )}
                    <span>
                      <strong>@{u.login}</strong>
                      {u.name && u.name !== u.login && <small className="muted">{u.name}</small>}
                    </span>
                  </Link>
                </td>
                <td>
                  <span className={`badge role-${u.role}`}>{ROLE_LABELS[u.role]}</span>
                  {u.suspended && <span className="badge badge-danger">Suspendu</span>}
                  {u.dev_account && <span className="badge">dev</span>}
                </td>
                <td>
                  {u.steps}
                  {u.verified > 0 && <small className="muted"> ({u.verified} ✔)</small>}
                </td>
                <td>{u.quiz_attempts}</td>
                <td>{u.certificates}</td>
                <td>{u.last_activity ? formatDate(u.last_activity) : "-"}</td>
                <td>{formatDate(u.created_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {data.pages > 1 && (
        <nav className="admin-pagination" aria-label="Pages">
          {current > 1 && <Link href={link(current - 1)}>← Précédente</Link>}
          <span>
            Page {current} / {data.pages}
          </span>
          {current < data.pages && <Link href={link(current + 1)}>Suivante →</Link>}
        </nav>
      )}
    </>
  );
}
