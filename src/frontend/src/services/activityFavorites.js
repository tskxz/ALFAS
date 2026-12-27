import { apiFetch, readJson } from "./api";

export async function getFavoriteActivities() {
  const response = await apiFetch("/api/users/me/favorite-activities");
  const data = await readJson(response);
  return data.items;
}

export async function addActivityFavorite(activityId) {
  const response = await apiFetch(`/api/activities/${activityId}/favorite`, {
    method: "POST",
  });
  const data = await readJson(response);
  return data.favorite;
}

export async function removeActivityFavorite(activityId) {
  const response = await apiFetch(`/api/activities/${activityId}/favorite`, {
    method: "DELETE",
  });
  if (!response.ok) {
    await readJson(response);
  }
}
