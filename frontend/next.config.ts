import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Comme dans le chapitre 13 : server.js autonome pour une image minimale.
  output: "standalone",
  poweredByHeader: false,
  // La section « Informations » s'appelle maintenant « Veille » : les anciens liens y mènent
  async redirects() {
    return [{ source: "/informations", destination: "/veille", permanent: true }];
  },
};

export default nextConfig;
