// Point d'entrée pour navigator.sendBeacon() : quand l'élève ferme l'onglet
// ou recharge la page pendant un quiz, le navigateur ne peut plus appeler
// une Server Action. Il envoie une « balise » ici (avec ses cookies), qu'on
// relaie à l'API avec le jeton de session.
import { forfeitQuizAttempt } from "@/lib/api";

export async function POST(_request: Request, { params }: { params: Promise<{ attemptId: string }> }) {
  const { attemptId } = await params;
  const result = await forfeitQuizAttempt(attemptId, "navigation");
  return new Response(null, { status: result.ok ? 204 : result.status });
}
