import Link from "next/link";

export default function NotFound() {
  return (
    <section className="hero container">
      <h1>404 - page introuvable</h1>
      <p>
        Ce cours ou ce chapitre n&apos;existe pas (encore). <Link href="/">Retour aux cours</Link>
      </p>
    </section>
  );
}
