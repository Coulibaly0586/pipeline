import type { MetadataRoute } from "next";
import { siteUrl } from "@/lib/site";

export const dynamic = "force-dynamic"; // PUBLIC_URL est lu au démarrage du serveur, pas au build

export default function robots(): MetadataRoute.Robots {
  return {
    rules: {
      userAgent: "*",
      allow: "/",
      // Pages personnelles, backoffice et routes techniques : rien à indexer.
      // Pas /certificat/ : LinkedIn lit robots.txt pour l'aperçu (la page porte déjà noindex)
      disallow: ["/admin", "/profil", "/revision", "/connexion", "/auth/", "/api/"],
    },
    sitemap: `${siteUrl()}/sitemap.xml`,
  };
}
