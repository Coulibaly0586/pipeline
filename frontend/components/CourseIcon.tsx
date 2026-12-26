import type { CourseIcon as IconName } from "@/lib/types";

// Pictogrammes génériques (pas de logos de marque), trait = currentColor.
const PATHS: Record<IconName, React.ReactNode> = {
  container: (
    <>
      <path d="M12 3 4 7.5v9L12 21l8-4.5v-9L12 3Z" />
      <path d="M4 7.5 12 12l8-4.5M12 12v9" />
    </>
  ),
  terminal: (
    <>
      <rect x="3" y="4" width="18" height="16" rx="2" />
      <path d="m7 9 3 3-3 3M13 15h4" />
    </>
  ),
  cluster: (
    <>
      <circle cx="12" cy="5" r="2.2" />
      <circle cx="5" cy="17" r="2.2" />
      <circle cx="19" cy="17" r="2.2" />
      <circle cx="12" cy="12.5" r="1.6" />
      <path d="M12 7.2v3.7M10.7 13.6 6.8 15.8M13.3 13.6l3.9 2.2" />
    </>
  ),
  infra: (
    <>
      <rect x="4" y="3.5" width="16" height="5" rx="1.2" />
      <rect x="4" y="9.5" width="16" height="5" rx="1.2" />
      <rect x="4" y="15.5" width="16" height="5" rx="1.2" />
      <path d="M7.5 6h.01M7.5 12h.01M7.5 18h.01" />
    </>
  ),
  shield: (
    <>
      <path d="M12 3 5 6v5.5c0 4.3 3 7.9 7 9.5 4-1.6 7-5.2 7-9.5V6l-7-3Z" />
      <path d="m9 12 2.2 2.2L15.5 10" />
    </>
  ),
  flow: (
    <>
      <circle cx="5.5" cy="7" r="2.2" />
      <circle cx="5.5" cy="17" r="2.2" />
      <circle cx="18.5" cy="12" r="2.2" />
      <path d="M7.7 7h3.3a3 3 0 0 1 3 3v0a2 2 0 0 0 2 2h.3M7.7 17h3.3a3 3 0 0 0 3-3" />
    </>
  ),
  // Git : une branche qui part du tronc puis le rejoint
  branch: (
    <>
      <circle cx="6.5" cy="5" r="2.2" />
      <circle cx="6.5" cy="19" r="2.2" />
      <circle cx="17.5" cy="9" r="2.2" />
      <path d="M6.5 7.2v9.6M17.5 11.2c0 3.6-3 5-8.6 6.2" />
    </>
  ),
  // Ansible : l'automatisation de la configuration
  gear: (
    <>
      <circle cx="12" cy="12" r="3" />
      <circle cx="12" cy="12" r="6.5" />
      <path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1" />
    </>
  ),
  // Observabilité : une courbe sur des axes
  chart: (
    <>
      <path d="M4 4v16h16" />
      <path d="m7.5 14.5 3.5-4 3 2.5 4.5-6" />
    </>
  ),
  // GitOps : la réconciliation continue entre Git et le cluster
  sync: (
    <>
      <path d="M19.5 9A8 8 0 0 0 5.2 7.2L4 8.5" />
      <path d="M4 4.5v4h4" />
      <path d="M4.5 15a8 8 0 0 0 14.3 1.8l1.2-1.3" />
      <path d="M20 19.5v-4h-4" />
    </>
  ),
  // Sécurité de Kubernetes : un cadenas
  lock: (
    <>
      <rect x="5" y="10.5" width="14" height="10" rx="2" />
      <path d="M8 10.5V7.5a4 4 0 0 1 8 0v3M12 14.5v2.5" />
    </>
  ),
};

export function CourseIcon({ name, size = 28 }: { name: IconName; size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.6"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      {PATHS[name]}
    </svg>
  );
}
