import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { CourseIcon } from "@/components/CourseIcon";
import { SkillBadge } from "@/components/SkillBadge";
import { getPublicProfile } from "@/lib/api";
import { publicUrl } from "@/lib/session";

type Props = { params: Promise<{ login: string }> };

const plural = (n: number) => (n > 1 ? "s" : "");
const date = (iso: string) => new Date(iso).toLocaleDateString("fr-FR", { year: "numeric", month: "long" });

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { login } = await params;
  const profile = await getPublicProfile(decodeURIComponent(login));
  if (!profile) return { title: "Profil introuvable" };
  const name = profile.name ?? profile.login;
  return {
    title: `${name} : portfolio DevOps`,
    description: `${profile.certificates.length} certificat${plural(profile.certificates.length)} et ${profile.projects.length} projet${plural(profile.projects.length)} final${plural(profile.projects.length)} réussi${plural(profile.projects.length)} sur Pipeline.`,
    alternates: { canonical: `/u/${encodeURIComponent(profile.login)}` },
  };
}

/** Le portfolio public d'un élève : ses certificats, ses projets finaux réussis et ses badges. */
export default async function PublicProfilePage({ params }: Props) {
  const { login } = await params;
  const profile = await getPublicProfile(decodeURIComponent(login));
  if (!profile) notFound();
  const name = profile.name ?? profile.login;
  const empty = profile.certificates.length + profile.projects.length + profile.badges.length === 0;

  return (
    <div className="container narrow portfolio">
      <header className="profile-head card">
        {profile.avatar_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={profile.avatar_url} alt="" width={72} height={72} className="profile-avatar" />
        ) : (
          <span className="avatar-fallback big" aria-hidden>
            {profile.login.slice(0, 1).toUpperCase()}
          </span>
        )}
        <div className="profile-identity">
          <span className="tag">Portfolio DevOps</span>
          <h1>{name}</h1>
          <p className="muted">
            @{profile.login} · sur Pipeline depuis {date(profile.member_since)}
          </p>
          <ul className="profile-facts" aria-label="En bref">
            <li>
              <strong>{profile.certificates.length}</strong> certificat{plural(profile.certificates.length)}
            </li>
            <li>
              <strong>{profile.projects.length}</strong> projet{plural(profile.projects.length)} final
              {plural(profile.projects.length)}
            </li>
            <li>
              <strong>{profile.validated_chapters}</strong> chapitre{plural(profile.validated_chapters)} validé
              {plural(profile.validated_chapters)}
            </li>
          </ul>
        </div>
      </header>

      <p className="muted portfolio-proof">
        Tout ce qui figure ici a été <strong>vérifié automatiquement</strong> : chaque étape par{" "}
        <code>pipeline check</code> sur la machine de l&apos;élève, chaque quiz réussi à 70 % au moins, chaque
        certificat vérifiable à son adresse.
      </p>

      {empty && <p className="card profile-empty">Pas encore de réussite à montrer : le parcours vient de commencer.</p>}

      {profile.projects.length > 0 && (
        <section aria-labelledby="projets">
          <h2 id="projets" className="portfolio-title">
            Projets finaux réussis
          </h2>
          <ul className="profile-current">
            {profile.projects.map((p) => {
              return (
                <li key={`${p.course_id}/${p.chapter_id}`} className={`card tone-${p.icon}`}>
                  <span className="profile-current-icon">
                    <CourseIcon name={p.icon} size={28} />
                  </span>
                  <div className="profile-current-body">
                    <strong>{p.title.replace(/^Projet final : /, "")}</strong>
                    <span className="muted">
                      Projet final du cours <Link href={`/cours/${p.course_id}/${p.chapter_id}`}>{p.course_title}</Link>
                      , mené seul à partir d&apos;un cahier des charges
                    </span>
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      )}

      {profile.certificates.length > 0 && (
        <section className="card certificates" aria-labelledby="certificats">
          <h2 id="certificats">Certificats</h2>
          <ul className="certificate-list">
            {profile.certificates.map((c) => (
              <li key={c.id} className="is-earned">
                <div className="certificate-info">
                  <strong>{c.course_title}</strong>
                  <span className="muted">Délivré en {date(c.issued_at)}</span>
                </div>
                <div className="certificate-action">
                  <Link href={`/certificat/${c.id}`} className="pill">
                    Vérifier<span className="sr-only"> le certificat {c.course_title}</span>
                  </Link>
                </div>
              </li>
            ))}
          </ul>
        </section>
      )}

      {profile.badges.length > 0 && (
        <section className="card badges-section" aria-labelledby="badges">
          <h2 id="badges">Badges de compétences</h2>
          <div className="badges-grid">
            {profile.badges.map((b) => (
              <SkillBadge
                key={`${b.course_id}-${b.module_title}`}
                id={`${b.course_id}-${b.module_title}`.toLowerCase().replace(/[^a-z0-9]+/g, "-")}
                courseTitle={b.course_title}
                moduleTitle={b.module_title}
                icon={b.icon}
                earned
                owner={profile.login}
                progress="Module validé"
                shareUrl={publicUrl(`/u/${encodeURIComponent(profile.login)}`)}
              />
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
