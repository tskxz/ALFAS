let sessionExpiryRedirected = false;

export function getAccessToken() {
  return sessionStorage.getItem("access_token") || localStorage.getItem("access_token");
}

function isAuthenticationRequest(url) {
  const path = new URL(url, window.location.href).pathname;
  return path === "/api/auth/login" || path === "/api/auth/register";
}

function expireSession() {
  sessionStorage.removeItem("access_token");
  localStorage.removeItem("access_token");

  if (!sessionExpiryRedirected) {
    sessionExpiryRedirected = true;
    const returnTo = `${window.location.pathname}${window.location.search}${window.location.hash}`;
    const query = new URLSearchParams({ sessionExpired: "1" });
    if (window.location.pathname !== "/login") {
      query.set("returnTo", returnTo);
    }
    window.location.replace(`/login?${query.toString()}`);
  }
}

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

export async function apiFetch(url, options = {}) {
  const headers = new Headers(options.headers);
  const token = getAccessToken();

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(url, { ...options, headers });
  if (response.status === 401 && token && !isAuthenticationRequest(url)) {
    expireSession();
  }

  return response;
}