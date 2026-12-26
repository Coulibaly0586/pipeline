import { ogCard, ogSize } from "@/lib/og";

export const alt = "Pipeline : apprends le DevOps en pratiquant";
export const size = ogSize;
export const contentType = "image/png";

export default function Image() {
  return ogCard({
    eyebrow: "Plateforme d'apprentissage DevOps",
    title: "Apprends le DevOps en pratiquant",
    subtitle: "Linux, Docker, CI/CD, DevSecOps, Terraform, Kubernetes : un projet réel, des vérifications automatiques.",
    footer: "Cours gratuits en français · un score et un certificat à la fin",
  });
}
