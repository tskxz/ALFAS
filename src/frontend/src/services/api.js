export async function readJson(response) {
  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const error = new Error(
      data.error || "Ocorreu um erro. Tente novamente.",
    );
    error.status = response.status;
    throw error;
  }

  return data;
}