"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { Icon } from "./Icon";

type Props = { user: { login: string; due: number } | null };

export function MobileMenu({ user }: Props) {
  const pathname = usePathname();
  // Le menu est ouvert pour la page où on l'a ouvert : naviguer le referme tout seul
  const [openedOn, setOpenedOn] = useState<string | null>(null);
  const open = openedOn === pathname;

  // Fermer avec la touche Échap
  useEffect(() => {
    if (!open) return;
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && setOpenedOn(null);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <div className="mobile-menu">
      <button
        type="button"
        className="icon-button"
        aria-expanded={open}
        aria-controls="menu-mobile"
        aria-label={open ? "Fermer le menu" : "Ouvrir le menu"}
        onClick={() => setOpenedOn(open ? null : pathname)}
      >
        <Icon name={open ? "close" : "menu"} size={20} />
      </button>
      {open && (
        <nav id="menu-mobile" className="mobile-panel" aria-label="Menu principal">
          <Link href="/cours">Cours</Link>
          <Link href="/missions">Mises en situation</Link>
          <Link href="/veille">Veille</Link>
          <Link href="/blog">Blog</Link>
          <Link href="/#methode">La méthode</Link>
          <Link href="/a-propos">À propos</Link>
          {user && <Link href="/revision">Révision{user.due > 0 ? ` (${user.due} aujourd'hui)` : ""}</Link>}
          {user ? <Link href="/profil">Mon profil ({user.login})</Link> : <Link href="/connexion">Se connecter</Link>}
          <Link href="/commencer" className="pill">
            Commencer
          </Link>
        </nav>
      )}
    </div>
  );
}
