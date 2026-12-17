import { useEffect, useState } from "react";
import { Navigate, useLocation } from "react-router-dom";

export default function ProtectedRoute({ children }) {
  const location = useLocation();
  const [status, setStatus] = useState("checking");

  useEffect(() => {
    let cancelled = false;

    async function verifySession() {
      const token = sessionStorage.getItem("access_token");

      if (!token) {
        setStatus("unauthenticated");
        return;
      }

      try {
        const response = await fetch("/api/auth/me", {
          headers: { Authorization: `Bearer ${token}` },
        });

        if (cancelled) return;

        if (response.status === 401) {
          sessionStorage.removeItem("access_token");
          setStatus("unauthenticated");
        } else if (!response.ok) {
          setStatus("error");
        } else {
          setStatus("authenticated");
        }
      } catch {
        if (!cancelled) setStatus("error");
      }
    }

    verifySession();
    return () => {
      cancelled = true;
    };
  }, []);

  if (status === "checking") {
    return <p role="status">A verificar sessão…</p>;
  }

  if (status === "unauthenticated") {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  if (status === "error") {
    return <p role="alert">Não foi possível verificar a sessão. Tente novamente.</p>;
  }

  return children;
}