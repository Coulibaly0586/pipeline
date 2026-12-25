import { notFound } from "next/navigation";
import { ContentEditor } from "@/components/admin/ContentEditor";
import { getContentStatus, getContentTree } from "@/lib/api";

export const metadata = { title: "Contenu des cours" };

type Props = { searchParams: Promise<{ fichier?: string }> };

export default async function AdminContentPage({ searchParams }: Props) {
  const { fichier } = await searchParams;
  const [tree, status] = await Promise.all([getContentTree(), getContentStatus()]);
  if (!tree || !status) notFound();
  return (
    <>
      <h1>Contenu des cours</h1>
      <p className="lead">
        Modifie n&apos;importe quel fichier de cours : chaque changement est validé en direct par les mêmes règles
        que la CI, rassemblé dans un panier, puis envoyé en <strong>pull request</strong> sur{" "}
        <code>
          {status.repo}@{status.base}
        </code>
        . La CI et le banc d&apos;essai la vérifient ; une fois fusionnée, elle est en ligne au déploiement suivant.
      </p>
      {!status.github_configured && (
        <p className="callout callout-warn">
          L&apos;envoi est désactivé tant que <code>GITHUB_CONTENT_TOKEN</code> n&apos;est pas configuré. Tu peux
          quand même éditer et valider (voir <code>docs/backoffice.md</code>).
        </p>
      )}
      <ContentEditor tree={tree} canPropose={status.github_configured} initialPath={fichier} />
    </>
  );
}
