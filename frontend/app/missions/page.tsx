import type { Metadata } from "next";
import Link from "next/link";
import { CourseIcon } from "@/components/CourseIcon";
import { Icon } from "@/components/Icon";
import { getCourse, getCourses, getMissions } from "@/lib/api";

export const metadata: Metadata = {
  title: "Mises en situation",
  description:
    "Des missions comme en entreprise : une demande, des contraintes, des livrables, et un accompagnement jalon par jalon jusqu'à la livraison.",
};

export default async function MissionsPage() {
  const [missions, courses] = await Promise.all([getMissions(), getCourses()]);
  const details = await Promise.all(missions.map((m) => getCourse(m.id)));
  const titre = (id: string) => courses.find((c) => c.id === id);

  return (
    <div className="container missions-page">
      <header className="page-head tint-warm">
        <span className="page-icon" aria-hidden>
          <Icon name="route" size={26} />
        </span>
        <span className="tag">Après les cours</span>
        <h1>Mises en situation</h1>
        <p className="lead">
          Une demande arrive, comme en entreprise : un contexte, des contraintes, des livrables. Tu avances jalon par
          jalon, avec la démarche qu&apos;une équipe suivrait, des imprévus en cours de route, et un débrief à chaque
          étape. Tout est vérifié sur ta machine, comme dans les cours.
        </p>
      </header>

      <ol className="missions-how" aria-label="Comment ça se passe">
        <li>
          <strong>Le brief</strong>
          <span>Qui demande quoi, pourquoi, et avec quelles contraintes.</span>
        </li>
        <li>
          <strong>Les jalons</strong>
          <span>Ce qu&apos;on attend, et comment on s&apos;y prendrait : à toi de choisir les commandes.</span>
        </li>
        <li>
          <strong>Les imprévus</strong>
          <span>Une panne, une demande urgente : comme dans la vraie vie.</span>
        </li>
        <li>
          <strong>Le débrief</strong>
          <span>La démarche commentée et les erreurs fréquentes, une fois le jalon validé.</span>
        </li>
      </ol>

      {details.length ? (
        <div className="missions-grid">
          {details.map(
            (mission) =>
              mission?.mission && (
                <Link key={mission.id} href={`/cours/${mission.id}`} className="mission-card">
                  <span className={`blog-card-icon tone-${mission.icon}`} aria-hidden>
                    <CourseIcon name={mission.icon} size={26} />
                  </span>
                  <span className="tag">{mission.level}</span>
                  <h2>{mission.title}</h2>
                  <p className="muted">
                    {mission.mission.demandeur} · {mission.mission.entreprise}
                  </p>
                  <p>{mission.description}</p>
                  <p className="mission-card-meta muted">
                    <Icon name="clock" size={14} /> environ {mission.mission.duree_heures} h · {mission.chapter_count} jalons
                  </p>
                  {mission.mission.prerequis.length > 0 && (
                    <p className="mission-card-meta muted">
                      Conseillé après :{" "}
                      {mission.mission.prerequis
                        .map((id) => titre(id)?.title.split(" - ")[0])
                        .filter(Boolean)
                        .join(", ")}
                    </p>
                  )}
                  <span className="blog-card-read">Voir la mission →</span>
                </Link>
              ),
          )}
        </div>
      ) : (
        <p className="card empty-state">La première mise en situation arrive bientôt.</p>
      )}
    </div>
  );
}
