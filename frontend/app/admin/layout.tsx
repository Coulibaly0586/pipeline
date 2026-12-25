import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { AdminNav } from "@/components/admin/AdminNav";
import { getMe } from "@/lib/api";

export const metadata: Metadata = { title: { default: "Backoffice", template: "%s · Backoffice" }, robots: { index: false } };

/** Le backoffice : éditeurs (contenu) et admins (tout). Pour les autres, il « n'existe pas ». */
export default async function AdminLayout({ children }: { children: React.ReactNode }) {
  const me = await getMe();
  const role = me?.role ?? (me?.is_admin ? "admin" : "eleve");
  if (role === "eleve") notFound();

  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <p className="admin-sidebar-title">
          Backoffice
          <span className={`badge role-${role}`}>{role === "admin" ? "Admin" : "Éditeur"}</span>
        </p>
        <AdminNav role={role} />
      </aside>
      <div className="admin-content">{children}</div>
    </div>
  );
}
