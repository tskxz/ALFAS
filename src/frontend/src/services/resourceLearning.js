import { apiFetch, readJson } from "./api";

export async function getPublicResources() {
  return readJson(await apiFetch("/api/public/resources"));
}

export async function getResourceLearning(resourceId) {
  return readJson(await apiFetch(`/api/resources/${resourceId}/learning`));
}

export async function getResourceQuiz(resourceId, quizKind) {
  return readJson(
    await apiFetch(`/api/resources/${resourceId}/quizzes/${quizKind}`),
  );
}

export async function submitResourceQuiz(resourceId, quizKind, answers) {
  return readJson(
    await apiFetch(`/api/resources/${resourceId}/quizzes/${quizKind}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ answers }),
    }),
  );
}

export async function completeResourceLevel(resourceId, levelId) {
  return readJson(
    await apiFetch(`/api/resources/${resourceId}/levels/${levelId}/complete`, {
      method: "POST",
    }),
  );
}
