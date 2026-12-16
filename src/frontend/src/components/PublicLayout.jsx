import { Link, NavLink } from "react-router-dom";

const navigation = [
  { to: "/areas-de-saude", label: "Áreas de saúde" },
  { to: "/noticias", label: "Notícias" },
  { to: "/agenda", label: "Agenda" },
];

export function PublicHeader() {
  const isLoggedIn = Boolean(sessionStorage.getItem("access_token"));
  return (
    <header className="site-header">
      <div className="site-header-inner">
        <Link className="site-brand" to="/" aria-label="ALFAS — página inicial">
          <span className="site-brand-mark" aria-hidden="true">A</span>
          <span className="site-brand-copy">
            <strong>alfas</strong>
            <small>literacia em saúde</small>
          </span>
        </Link>

        <nav className="site-nav" aria-label="Navegação principal">
          {navigation.map((item) => (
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
            <Link className="site-login-link" to="/perfil">O meu perfil</Link>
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

export function PublicFooter() {
  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <Link className="site-footer-brand" to="/">alfas</Link>
        <p>Aprender hoje para cuidar melhor amanhã.</p>
        <nav aria-label="Navegação de rodapé">
          {navigation.map((item) => (
            <Link key={item.to} to={item.to}>{item.label}</Link>
          ))}
        </nav>
        <span className="site-footer-copy">© {new Date().getFullYear()} ALFAS</span>
      </div>
    </footer>
  );
}

export function PublicLayout({ children }) {
  return (
    <div className="public-site">
      <a className="skip-link" href="#main-content">Saltar para o conteúdo</a>
      <PublicHeader />
      {children}
      <PublicFooter />
    </div>
  );
}

export function DataNotice({ notice }) {
  if (!notice) return null;

  return (
    <div className="data-notice" role="status">
      <span aria-hidden="true">i</span>
      {notice}
    </div>
  );
}

export function PageIntro({ eyebrow, title, description }) {
  return (
    <div className="page-intro">
      <span className="eyebrow">{eyebrow}</span>
      <h1>{title}</h1>
      <p>{description}</p>
    </div>
  );
}
