import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Comme dans le chapitre 13 : server.js autonome pour une image minimale.
  output: "standalone",
  poweredByHeader: false,
};

export default nextConfig;
