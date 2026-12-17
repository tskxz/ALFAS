import { apiFetch, readJson } from "./api";

export async function getSchoolyears() {
  return readJson(await apiFetch("/api/schoolyears"));
}

export async function getGenders() {
  return readJson(await apiFetch("/api/genders"));
}
