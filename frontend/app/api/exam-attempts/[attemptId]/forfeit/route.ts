// Balise d'abandon de l'examen blanc (fermeture d'onglet, rechargement) :
// même principe que pour les quiz, voir app/api/quiz-attempts/.../forfeit.
import { forfeitExamAttempt } from "@/lib/api";

export async function POST(_request: Request, { params }: { params: Promise<{ attemptId: string }> }) {
  const { attemptId } = await params;
  const result = await forfeitExamAttempt(attemptId, "navigation");
  return new Response(null, { status: result.ok ? 204 : result.status });
}
