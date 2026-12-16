import { readJson } from "./api";

export async function getSchoolyears() {
  return readJson(await fetch("/api/schoolyears"));
}

export async function getGenders() {
  return readJson(await fetch("/api/genders"));
}
