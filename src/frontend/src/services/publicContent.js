import {
  demoActivities,
  demoHealthAreas,
  demoNews,
} from "../data/publicContent";
import { apiFetch } from "./api";

const PUBLIC_ENDPOINTS = {
  healthAreas: "/api/public/health-areas",
  news: "/api/public/news",
  activities: "/api/public/activities",
};

const DEMO_CONTENT = {
  healthAreas: demoHealthAreas,
  news: demoNews,
  activities: demoActivities,
};

export async function getPublicContent(collection) {
  const endpoint = PUBLIC_ENDPOINTS[collection];

  if (!endpoint) {
    throw new Error(`Coleção pública desconhecida: ${collection}`);
  }

  try {
    const response = await apiFetch(endpoint);
    if (!response.ok) {
      throw new Error(`A API respondeu com o estado ${response.status}.`);
    }

    const payload = await response.json();
    const items = Array.isArray(payload) ? payload : payload.items;
    if (!Array.isArray(items)) {
      throw new Error("A resposta da API não contém uma lista de conteúdos.");
    }

    return { items, source: "api", notice: "" };
  } catch (error) {
    return {
      items: DEMO_CONTENT[collection],
      source: "demo",
      notice: `Não foi possível carregar os dados da API (${error.message}). A mostrar conteúdo demonstrativo.`,
    };
  }
}
