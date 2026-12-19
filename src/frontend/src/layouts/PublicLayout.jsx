import { Navbar } from "../components/navbar";
import { Footer } from "../components/footer";

export function PublicLayout({ children }) {
  return (
    <div className="public-site">
      <a className="skip-link" href="#main-content">Saltar para o conteúdo</a>
      <Navbar />
      {children}
      <Footer />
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
