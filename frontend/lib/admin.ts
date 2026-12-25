// Petits utilitaires d'affichage du backoffice (partagés serveur et client).

const dateTime = new Intl.DateTimeFormat("fr-FR", {
  day: "numeric",
  month: "short",
  year: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  timeZone: "Europe/Paris",
});
const date = new Intl.DateTimeFormat("fr-FR", { day: "numeric", month: "short", year: "numeric", timeZone: "Europe/Paris" });

export const formatDateTime = (value: string) => dateTime.format(new Date(value));
export const formatDate = (value: string) => date.format(new Date(value));

const ACTIONS: Record<string, string> = {
  "user.role": "rôle modifié",
  "user.suspend": "compte suspendu",
  "user.unsuspend": "compte réactivé",
  "user.reset_progress": "progression remise à zéro",
  "user.delete": "compte supprimé",
  "certificate.revoke": "certificat révoqué",
  "news.hide": "article masqué",
  "news.show": "article réaffiché",
  "news.fetch": "collecte des actualités",
  "content.propose": "proposition de contenu",
};

export const actionLabel = (action: string) => ACTIONS[action] ?? action;
export const ROLE_LABELS = { eleve: "Élève", editeur: "Éditeur", admin: "Admin" } as const;
