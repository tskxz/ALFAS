import { readJson } from "./api";

export async function getUserProfile(token) {
  const response = await fetch("/api/users/profile", {
    headers: { Authorization: `Bearer ${token}` },
  });
  const data = await readJson(response);
  return data.profile;
}

export async function updateUserProfile(token, updates) {
  const response = await fetch("/api/users/profile", {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify(updates),
  });
  const data = await readJson(response);
  return data.profile;
}
