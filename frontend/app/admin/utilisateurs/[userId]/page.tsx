import Link from "next/link";
import { notFound } from "next/navigation";
import { UserActions } from "@/components/admin/UserActions";
import { getAdminUser, getMe } from "@/lib/api";
import { formatDate, formatDateTime, ROLE_LABELS } from "@/lib/admin";

export const metadata = { title: "Utilisateur" };

type Props = { params: Promise<{ userId: string }> };

export default async function AdminUserPage({ params }: Props) {
  const id = Number((await params).userId);
  const [user, me] = await Promise.all([Number.isInteger(id) ? getAdminUser(id) : null, getMe()]);
  if (!user || !me) notFound();
  const self = me.user.id === user.id;

  return (
    <>
      <nav className="breadcrumb">
        <Link href="/admin/utilisateurs">Utilisateurs</Link> / @{user.login}
      </nav>
      <header className="admin-user-head card">
        {user.avatar_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={user.avatar_url} alt="" width={64} height={64} className="profile-avatar" />
        ) : (
          <span className="avatar-fallback big" aria-hidden>
            {user.login.slice(0, 1).toUpperCase()}
          </span>
        )}
        <div>
          <h1>{user.name ?? user.login}</h1>
          <p className="muted">
            @{user.login} · <span className={`badge role-${user.role}`}>{ROLE_LABELS[user.role]}</span>
            {user.suspended && <span className="badge badge-danger">Suspendu</span>}
            {user.dev_account && <span className="badge">compte de développement</span>}
          </p>
        </div>
      </header>

      <dl className="admin-tiles compact">
        <div className="admin-tile">
          <dt className="admin-tile-label">Étapes faites</dt>
          <dd>{user.steps}</dd>
        </div>
        <div className="admin-tile">
          <dt className="admin-tile-label">Validées par pipeline check</dt>
          <dd>{user.verified}</dd>
        </div>
        <div className="admin-tile">
          <dt className="admin-tile-label">Tentatives de quiz</dt>
          <dd>{user.quiz_attempts}</dd>
        </div>
        <div className="admin-tile">
          <dt className="admin-tile-label">Certificats</dt>
          <dd>{user.certificates}</dd>
        </div>
      </dl>
      <p className="muted">
        Inscrit le {formatDate(user.created_at)}
        {user.last_activity && ` · dernière activité le ${formatDateTime(user.last_activity)}`}
      </p>

      <UserActions user={user} self={self} />
    </>
  );
}
