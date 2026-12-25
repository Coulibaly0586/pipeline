import "./globals.css";

export const metadata = {
  title: "Nourri",
  description: "Recettes simples et de saison",
};

export default function RootLayout({ children }) {
  return (
    <html lang="fr">
      <body>{children}</body>
    </html>
  );
}
