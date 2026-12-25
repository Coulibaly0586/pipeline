import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { PrintButton } from "@/components/PrintButton";
import { getCertificate } from "@/lib/api";
import { publicUrl } from "@/lib/session";

type Props = { params: Promise<{ certificateId: string }> };

const dateFormat = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "long", year: "numeric", timeZone: "Europe/Paris" });

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const cert = await getCertificate((await params).certificateId);
  if (!cert) return { title: "Certificat introuvable" };
  const title = `Certificat : ${cert.course_title}`;
  const description = `${cert.holder_name} a terminé le cours « ${cert.course_title} » sur Pipeline : ${cert.chapters} chapitres pratiques validés automatiquement.`;
  return { title, description, openGraph: { title, description, type: "article" }, robots: { index: false } };
}

export default async function CertificatePage({ params }: Props) {
  const { certificateId } = await params;
  const cert = await getCertificate(certificateId);
  if (!cert) notFound();

  const url = publicUrl(`/certificat/${cert.id}`);
  const issued = new Date(cert.issued_at.endsWith("Z") ? cert.issued_at : `${cert.issued_at}Z`);
  // « Ajouter au profil » de LinkedIn : la section Licences et certifications, pré-remplie
  const linkedinAdd = new URL("https://www.linkedin.com/profile/add");
  linkedinAdd.search = new URLSearchParams({
    startTask: "CERTIFICATION_NAME",
    name: cert.course_title,
    organizationName: "Pipeline",
    issueYear: String(issued.getUTCFullYear()),
    issueMonth: String(issued.getUTCMonth() + 1),
    certUrl: url,
    certId: cert.id,
  }).toString();
  const linkedinShare = `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(url)}`;

  return (
    <div className="container certificate-page">
      <article className="certificate" aria-labelledby="certificat-titre">
        <p className="certificate-brand">▸ pipeline</p>
        <p className="certificate-kicker">Certificat de réussite</p>
        <h1 id="certificat-titre">{cert.holder_name}</h1>
        <p className="certificate-handle">@{cert.holder_login}</p>
        <p className="certificate-text">a terminé le cours</p>
        <p className="certificate-course">{cert.course_title}</p>
        <dl className="certificate-facts">
          <div>
            <dt>Chapitres validés</dt>
            <dd>{cert.chapters}</dd>
          </div>
          <div>
            <dt>Heures de pratique</dt>
            <dd>{String(cert.hours).replace(".", ",")}</dd>
          </div>
          <div>
            <dt>Moyenne aux quiz</dt>
            <dd>{cert.quiz_percent} %</dd>
          </div>
        </dl>
        <p className="certificate-proof">
          Chaque étape a été vérifiée automatiquement par <code>pipeline check</code> sur la machine de
          l&apos;élève, et chaque quiz réussi à 70 % au moins.
        </p>
        <footer className="certificate-footer">
          <span>Délivré le {dateFormat.format(issued)}</span>
          <span className="certificate-id">N° {cert.id}</span>
        </footer>
      </article>

      <div className="certificate-actions no-print">
        <a href={linkedinAdd.toString()} className="pill" target="_blank" rel="noopener noreferrer">
          Ajouter à mon profil LinkedIn
        </a>
        <a href={linkedinShare} className="pill pill-ghost" target="_blank" rel="noopener noreferrer">
          Partager sur LinkedIn
        </a>
        <PrintButton />
        <Link href={`/cours/${cert.course_id}`} className="muted">
          Voir le cours →
        </Link>
      </div>
      <p className="muted certificate-verify no-print">
        Adresse de vérification publique : <code>{url}</code>
      </p>
    </div>
  );
}
