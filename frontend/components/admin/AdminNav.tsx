"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { Role } from "@/lib/types";

const LINKS: { href: string; label: string; roles: Role[] }[] = [
  { href: "/admin", label: "Vue d'ensemble", roles: ["admin"] },
  { href: "/admin/analyse", label: "Analyse pédagogique", roles: ["admin", "editeur"] },
  { href: "/admin/contenu", label: "Contenu des cours", roles: ["admin", "editeur"] },
  { href: "/admin/propositions", label: "Propositions (PR)", roles: ["admin", "editeur"] },
  { href: "/admin/utilisateurs", label: "Utilisateurs et rôles", roles: ["admin"] },
  { href: "/admin/certificats", label: "Certificats", roles: ["admin"] },
  { href: "/admin/actualites", label: "Actualités", roles: ["admin"] },
  { href: "/admin/avis", label: "Avis des élèves", roles: ["admin"] },
  { href: "/admin/journal", label: "Journal d'audit", roles: ["admin"] },
];

export function AdminNav({ role }: { role: Role }) {
  const pathname = usePathname();
  return (
    <nav aria-label="Backoffice" className="admin-nav">
      {LINKS.filter((link) => link.roles.includes(role)).map((link) => {
        const active = link.href === "/admin" ? pathname === "/admin" : pathname.startsWith(link.href);
        return (
          <Link key={link.href} href={link.href} aria-current={active ? "page" : undefined}>
            {link.label}
          </Link>
        );
      })}
      <Link href="/profil" className="admin-nav-back">
        ← Retour au site
      </Link>
    </nav>
  );
}
