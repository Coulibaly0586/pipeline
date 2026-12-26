import Link from "next/link";
import { redirect } from "next/navigation";
import { Icon, type IconName } from "@/components/Icon";
import { getCourses, getNews, getStats, type CourseSummary } from "@/lib/api";
import { byPath, LEARNING_PATH } from "@/lib/path";

const FAQ: { q: string; a: React.ReactNode }[] = [
  {
    q: "Pipeline est-il gratuit ?",
    a: "Oui. Tous les cours, les vérifications, les quiz, l'examen blanc et les certificats sont gratuits. Il suffit d'un compte GitHub pour enregistrer ta progression.",
  },
  {
    q: "Par quel cours commencer ?",
    a: (
      <>
        Par Linux si le terminal est encore nouveau pour toi, puis Git et Docker. Le{" "}
        <Link href="/cours#parcours">parcours conseillé</Link> donne l&apos;ordre : chaque cours s&apos;appuie sur les
        précédents et réutilise le même projet.
      </>
    ),
  },
  {
    q: "De quelle machine ai-je besoin ?",
    a: (
      <>
        D&apos;un ordinateur capable de faire tourner une VM Linux : le <Link href="/commencer">lab Pipeline</Link> se
        crée en une commande avec Multipass. Les cours Kubernetes, Terraform, DevSecOps et CI/CD se suivent aussi
        dans GitHub Codespaces, sans rien installer.
      </>
    ),
  },
  {
    q: "Comment mon travail est-il vérifié ?",
    a: "La CLI pipeline lance des vérifications sur ta machine (fichiers, conteneurs, ports…) et envoie les résultats au serveur, qui les juge : les valeurs attendues ne quittent jamais la plateforme. Chaque étape validée compte dans ton score.",
  },
  {
    q: "Le certificat a-t-il une valeur ?",
    a: "Il prouve que tu as réalisé toutes les étapes pratiques d'un cours, vérifiées automatiquement, et obtenu au moins 70 % à chaque quiz. Il a une adresse publique vérifiable, à ajouter sur LinkedIn. Ce n'est pas une certification officielle (DCA, CKA…), mais une bonne préparation.",
  },
];

type Props = { searchParams: Promise<{ niveau?: string }> };

export default async function HomePage({ searchParams }: Props) {
  const { niveau } = await searchParams;
  // Anciens liens « /?niveau=… » : les cours ont maintenant leur page
  if (niveau) redirect(`/cours?niveau=${encodeURIComponent(niveau)}`);
  const [unsorted, stats, news] = await Promise.all([getCourses(), getStats(), getNews({})]);
  const courses = byPath(unsorted);
  const path = LEARNING_PATH.map((p) => ({ ...p, course: courses.find((c) => c.id === p.id) })).filter(
    (p): p is typeof p & { course: CourseSummary } => p.course?.status === "available",
  );
  const first = path[0]?.course;
  const latest = news?.items.slice(0, 3) ?? [];

  const features: { icon: IconName; title: string; text: string }[] = [
    {
      icon: "checkCircle",
      title: stats ? `${stats.checks} vérifications automatiques` : "Des vérifications automatiques",
      text: "pipeline check contrôle ton travail sur ta machine, étape par étape, avec un indice quand ça coince.",
    },
    {
      icon: "help",
      title: stats ? `${stats.quiz_questions} questions de quiz` : "Des quiz à chaque chapitre",
      text: "En mode examen, avec la correction et l'explication de chaque réponse.",
    },
    {
      icon: "clock",
      title: "Examens blancs chronométrés",
      text: "Sur tout le cours, au format de la certification, avec un score par module.",
    },
    {
      icon: "refresh",
      title: "Révision espacée",
      text: "Tes erreurs reviennent 1, 3, 7 puis 21 jours plus tard, jusqu'à ce que tu les maîtrises.",
    },
    {
      icon: "award",
      title: "Certificats vérifiables",
      text: "Une adresse publique qui prouve ce que tu as réalisé, à partager sur LinkedIn.",
    },
    {
      icon: "terminal",
      title: "Un lab prêt en une commande",
      text: "Une VM Linux avec Multipass, ou GitHub Codespaces dans le navigateur pour plusieurs cours.",
    },
  ];

  return (
    <>
      <section className="hero-band">
        <div className="hero-inner">
          <h1>
            Quand le DevOps devient <span className="hl">CONCRET</span> à apprendre avec Pipeline
          </h1>
          <p className="hero-lead">
            Des cours écrits, un projet fil rouge réel et des vérifications automatiques à chaque étape. Tu lis peu,
            tu pratiques beaucoup, et tu sais exactement où tu en es.
          </p>
          <div className="hero-actions">
            <Link href={`/cours/${first?.id ?? "docker-dca"}`} className="pill pill-lg">
              Commencer par {first ? first.title.split(" pour ")[0].split(" - ")[0] : "Docker"} →
            </Link>
            <Link href="/cours" className="pill pill-lg pill-ghost">
              Voir les cours
            </Link>
          </div>
          {stats && (
            // Chiffres calculés par l'API depuis le contenu : ils suivent les nouveaux chapitres
            <dl className="hero-stats">
              <div>
                <dt>chapitres</dt>
                <dd>{stats.chapters_available}</dd>
              </div>
              <div>
                <dt>vérifications</dt>
                <dd>{stats.checks}</dd>
              </div>
              <div>
                <dt>questions de quiz</dt>
                <dd>{stats.quiz_questions}</dd>
              </div>
              <div>
                <dt>de pratique</dt>
                <dd>{String(stats.hours).replace(".", ",")} h</dd>
              </div>
            </dl>
          )}
          <div className="terminal hero-terminal" aria-hidden>
            <div className="terminal-bar">
              <i />
              <i />
              <i />
              <span>~/nourri</span>
            </div>
            <pre>
              <span className="t-prompt">$</span> pipeline check docker-dca 13{"\n"}
              <span className="t-ok">✔</span> Le Dockerfile contient 3 étapes{"\n"}
              <span className="t-ok">✔</span> L&apos;image fait moins de 300 Mo{"\n"}
              <span className="t-ok">✔</span> Le processus tourne en non-root{"\n"}
              <span className="t-ko">✘</span> Le site répond sur :3000{"\n"}
              {"  "}
              <span className="t-dim">→ indice : le conteneur est-il démarré ?</span>
              {"\n\n"}
              <span className="t-score">Score pratique : 65/80</span>
            </pre>
          </div>
        </div>
      </section>

      <div className="container home">
        <section className="home-section" aria-labelledby="problemes-titre">
          <div className="section-intro">
            <h2 id="problemes-titre">Les problèmes habituels quand on apprend le DevOps</h2>
            <p>Entre les tutos, la documentation et les certifications, on se perd vite.</p>
          </div>
          <div className="grid grid-3">
            <article className="problem-card">
              <div className="problem-visual" aria-hidden>
                <ul className="pv-list">
                  <li>Docker en 10 minutes</li>
                  <li>Kubernetes pour les nuls (2019)</li>
                  <li>Le vrai tuto Terraform, partie 7</li>
                  <li>Pourquoi ce tuto ne marche plus ?</li>
                </ul>
              </div>
              <h3>Des tutos qui ne marchent pas chez toi</h3>
              <p>Versions dépassées, étapes sautées, chacun sa méthode : impossible de savoir laquelle suivre.</p>
            </article>
            <article className="problem-card">
              <div className="problem-visual" aria-hidden>
                <div className="pv-bars">
                  <span>Théorie lue</span>
                  <i style={{ width: "96%" }} />
                  <span>Pratiqué</span>
                  <i className="is-low" style={{ width: "6%" }} />
                </div>
              </div>
              <h3>Beaucoup de théorie, peu de pratique</h3>
              <p>Des heures de vidéos, mais jamais un vrai projet à construire et à faire tourner soi-même.</p>
            </article>
            <article className="problem-card">
              <div className="problem-visual" aria-hidden>
                <div className="pv-term">
                  <span className="t-prompt">$</span> docker compose up -d
                  <br />
                  <span className="t-dim">… ça a l&apos;air de marcher ?</span>
                  <b>?</b>
                </div>
              </div>
              <h3>Personne pour vérifier</h3>
              <p>Tu ne sais jamais si ce que tu as fait est juste, ni ce qu&apos;il te manque pour l&apos;examen.</p>
            </article>
          </div>
        </section>

        <section id="methode" className="home-section" aria-labelledby="methode-titre">
          <div className="section-intro">
            <h2 id="methode-titre">
              Une méthode <span className="hl">SIMPLE</span>
              <br />
              pour un apprentissage <span className="hl">EFFICACE</span>
            </h2>
            <p>Lire l&apos;essentiel, pratiquer sur un vrai projet, et savoir exactement ce que tu maîtrises.</p>
            <Link href="/commencer" className="pill">
              Commencer maintenant
            </Link>
          </div>
          <ol className="grid grid-3 steps-home">
            <li className="step-card">
              <span className="step-num">01</span>
              <h3>10 % de théorie</h3>
              <p>Une théorie courte et ciblée, avec les pièges d&apos;examen. Pas de vidéo de 40 minutes.</p>
            </li>
            <li className="step-card">
              <span className="step-num">02</span>
              <h3>90 % de pratique</h3>
              <p>Chaque chapitre fait avancer un projet fil rouge, avec des commandes à copier et des indices.</p>
            </li>
            <li className="step-card">
              <span className="step-num">03</span>
              <h3>Un score à chaque étape</h3>
              <p>Vérifications automatiques et quiz en mode examen : tu sais où tu en es, à tout moment.</p>
            </li>
          </ol>
        </section>

        <section className="home-section courses-teaser" aria-labelledby="cours-titre">
          <div className="section-intro">
            <h2 id="cours-titre">
              {courses.length} cours, du <span className="hl">terminal</span> au cluster
            </h2>
            <p>
              Linux, Git, Docker, CI/CD, DevSecOps, Terraform, Ansible, l&apos;observabilité, Kubernetes et GitOps : chaque cours s&apos;appuie sur les
              précédents et fait avancer un vrai projet.
            </p>
            <Link href="/cours" className="pill pill-lg">
              Voir les cours →
            </Link>
          </div>
        </section>

        <section className="home-section" aria-labelledby="pourquoi-titre">
          <div className="section-intro">
            <h2 id="pourquoi-titre">Pourquoi Pipeline est la plateforme la plus complète pour pratiquer le DevOps ?</h2>
            <p>Tout ce qu&apos;il faut pour passer de la lecture à la pratique, puis à la certification.</p>
          </div>
          <div className="grid grid-3">
            {features.map((f) => (
              <div key={f.title} className="feature-card">
                <span className="feature-icon" aria-hidden>
                  <Icon name={f.icon} size={22} />
                </span>
                <h3>{f.title}</h3>
                <p>{f.text}</p>
              </div>
            ))}
          </div>
        </section>

        {latest.length > 0 && (
          <section id="actualites" className="home-section" aria-labelledby="actualites-titre">
            <div className="section-head">
              <h2 className="section-title" id="actualites-titre">
                Dernières informations
              </h2>
              <Link href="/informations" className="muted">
                Toutes les informations →
              </Link>
            </div>
            <ul className="news-teaser">
              {latest.map((item) => (
                <li key={item.id} className="card">
                  <span className="news-source">{item.source_name}</span>
                  <a href={item.url} target="_blank" rel="noopener noreferrer nofollow" lang={item.lang}>
                    {item.title}
                    <span className="sr-only"> (nouvel onglet)</span>
                  </a>
                  {item.tags.length > 0 && <span className="course-meta">{item.tags.join(" · ")}</span>}
                </li>
              ))}
            </ul>
          </section>
        )}

        <section id="faq" className="home-section" aria-labelledby="faq-titre">
          <div className="section-intro">
            <h2 id="faq-titre">Les questions fréquentes</h2>
            <p>
              Une autre question ? <Link href="/a-propos">Tout savoir sur Pipeline</Link>.
            </p>
          </div>
          <div className="faq">
            {FAQ.map((item) => (
              <details key={item.q}>
                <summary>
                  {item.q}
                  <Icon name="chevron" size={18} className="faq-chevron" />
                </summary>
                <p>{item.a}</p>
              </details>
            ))}
          </div>
        </section>

        <section className="cta-band">
          <h2>
            Prêt à passer à la <span className="hl">pratique</span> ?
          </h2>
          <p>Crée ton lab, connecte la CLI, et valide ta première étape en quelques minutes.</p>
          <Link href="/commencer" className="pill pill-lg">
            Commencer gratuitement →
          </Link>
          <p className="cta-stack-title">Une plateforme construite avec ce qu&apos;elle enseigne :</p>
          <ul className="stack-list">
            <li>Docker</li>
            <li>GitHub Actions</li>
            <li>Trivy</li>
            <li>Terraform</li>
            <li>Kubernetes</li>
            <li>Prometheus</li>
          </ul>
        </section>
      </div>
    </>
  );
}
