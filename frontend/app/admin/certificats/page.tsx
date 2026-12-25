import Link from "next/link";
import { notFound } from "next/navigation";
import { RowAction } from "@/components/admin/RowAction";
import { getAdminCertificates } from "@/lib/api";
import { formatDate } from "@/lib/admin";

export const metadata = { title: "Certificats" };

export default async function AdminCertificatesPage() {
  const certificates = await getAdminCertificates();
  if (!certificates) notFound();

  return (
    <>
      <h1>Certificats</h1>
      <p className="lead">
        {certificates.length} certificat{certificates.length > 1 ? "s" : ""} délivré{certificates.length > 1 ? "s" : ""}.
        Révoquer un certificat le retire : son adresse publique ne le confirme plus.
      </p>
      <div className="admin-table-wrap">
        <table className="admin-table">
          <thead>
            <tr>
              <th>Titulaire</th>
              <th>Cours</th>
              <th>Quiz</th>
              <th>Délivré le</th>
              <th>
                <span className="sr-only">Actions</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {certificates.map((c) => (
              <tr key={c.id}>
                <td>@{c.holder_login}</td>
                <td>
                  <Link href={`/certificat/${c.id}`}>{c.course_title}</Link>
                </td>
                <td>{c.quiz_percent} %</td>
                <td>{formatDate(c.issued_at)}</td>
                <td>
                  <RowAction
                    kind="revoke-certificate"
                    id={c.id}
                    label="Révoquer"
                    confirm={`Révoquer le certificat « ${c.course_title} » de @${c.holder_login} ?`}
                    danger
                  />
                </td>
              </tr>
            ))}
            {certificates.length === 0 && (
              <tr>
                <td colSpan={5} className="muted">
                  Aucun certificat pour l&apos;instant.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}
