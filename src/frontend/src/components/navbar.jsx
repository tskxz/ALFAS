import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";
import { apiFetch, getAccessToken } from "../services/api";

export const publicNavigation = [
  { to: "/areas-de-saude", label: "Áreas de saúde" },
  { to: "/recursos", label: "Recursos" },
  { to: "/noticias", label: "Notícias" },
  { to: "/agenda", label: "Agenda" },
];

export function Navbar() {
  const navigate = useNavigate();
  const [loggingOut, setLoggingOut] = useState(false);
  const isLoggedIn = Boolean(getAccessToken());

  async function handleLogout() {
    if (loggingOut) return;

    setLoggingOut(true);
    try {
      await apiFetch("/api/auth/logout", { method: "POST" });
    } catch (error) {
      console.error("Não foi possível terminar a sessão no servidor.", error);
    } finally {
      sessionStorage.removeItem("access_token");
      localStorage.removeItem("access_token");
      setLoggingOut(false);
      navigate("/", { replace: true });
    }
  }

  return (
    <header className="site-header">
      <div className="site-header-inner">
        <Link className="site-brand" to="/" aria-label="ALFAS página inicial">
          <span className="site-brand-mark" aria-hidden="true">A</span>
          <span className="site-brand-copy">
            <strong>alfas</strong>
            <small>literacia em saúde</small>
          </span>
        </Link>

        <nav className="site-nav" aria-label="Navegação principal">
          {publicNavigation.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `site-nav-link${isActive ? " active" : ""}`}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <div className="site-header-actions">
          {isLoggedIn ? (
            <>
              <Link className="site-login-link" to="/perfil">O meu perfil</Link>
              <button
                type="button"
                className="site-logout-button"
                onClick={handleLogout}
                disabled={loggingOut}
              >
                {loggingOut ? "A sair…" : "Terminar sessão"}
              </button>
            </>
          ) : (
            <>
              <Link className="site-login-link" to="/login">Entrar</Link>
              <Link className="site-register-link" to="/registar">Criar conta</Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}