import Link from "next/link";
import type { CourseSummary, MissionBrief as Brief } from "@/lib/types";
import { CourseIcon } from "./CourseIcon";
import { Icon } from "./Icon";
import { Markdown } from "./Markdown";

/** Le brief d'une mise en situation : la demande telle qu'elle arrive en entreprise. */
export function MissionBrief({ mission, courses }: { mission: Brief; courses: CourseSummary[] }) {
  const prerequis = mission.prerequis
    .map((id) => courses.find((c) => c.id === id))
    .filter((c): c is CourseSummary => Boolean(c));

  return (
    <section className="mission-brief" aria-labelledby="la-demande">
      <div className="mission-mail card">
        <p className="mission-mail-head">
          <Icon name="users" size={18} />
          <span>
            <strong>{mission.demandeur}</strong>
            <span className="muted"> · {mission.entreprise}</span>
          </span>
        </p>
        <h2 id="la-demande">La demande</h2>
        <div className="prose">
          <Markdown>{mission.demande}</Markdown>
        </div>
      </div>

      <div className="mission-cadre">
        <div className="card">
          <h3>
            <Icon name="alert" size={16} /> Les contraintes
          </h3>
          <ul>
            {mission.contraintes.map((c) => (
              <li key={c}>{c}</li>
            ))}
          </ul>
        </div>
        <div className="card">
          <h3>
            <Icon name="check" size={16} /> Ce que tu livres
          </h3>
          <ul>
            {mission.livrables.map((l) => (
              <li key={l}>{l}</li>
            ))}
          </ul>
        </div>
        <div className="card">
          <h3>
            <Icon name="clock" size={16} /> Avant de commencer
          </h3>
          <p className="muted">Compte environ {mission.duree_heures} h. Les cours conseillés avant :</p>
          <ul className="mission-prerequis">
            {prerequis.map((c) => (
              <li key={c.id}>
                <Link href={`/cours/${c.id}`}>
                  <span className={`blog-filter-icon tone-${c.icon}`} aria-hidden>
                    <CourseIcon name={c.icon} size={16} />
                  </span>
                  {c.title.split(" - ")[0]}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
