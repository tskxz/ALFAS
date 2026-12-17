import { apiFetch, readJson } from "./api";

export async function getUserProfile() {
  const response = await apiFetch("/api/users/profile");
  const data = await readJson(response);
  return data.profile;
}

export async function updateUserProfile(updates) {
  const response = await apiFetch("/api/users/profile", {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(updates),
  });
  const data = await readJson(response);
  return data.profile;
}
