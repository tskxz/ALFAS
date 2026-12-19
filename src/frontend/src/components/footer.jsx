import { Link } from "react-router-dom";
import { publicNavigation } from "./navbar";

export function Footer() {
  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <Link className="site-footer-brand" to="/">alfas</Link>
        <p>Aprender hoje para cuidar melhor amanhã.</p>
        <nav aria-label="Navegação de rodapé">
          {publicNavigation.map((item) => (
            <Link key={item.to} to={item.to}>{item.label}</Link>
          ))}
        </nav>
      </div>
    </footer>
  );
}