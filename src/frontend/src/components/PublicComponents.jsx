import { Link } from "react-router-dom";

export function PageHero({ variant = "", intro, art }) {
  return (
    <section className={`page-hero ${variant}`}>
      <div className="page-hero-inner">
        {intro}
        {art}
      </div>
    </section>
  );
}

export function SectionHeading({ eyebrow, title, description, id, aside }) {
  return (
    <div className="section-heading">
      <div>
        <span className="eyebrow">{eyebrow}</span>
        <h2 id={id}>{title}</h2>
      </div>
      {description ? <p>{description}</p> : aside}
    </div>
  );
}

export function LoadingMessage({ children }) {
  return (
    <p className="loading-message" role="status">
      {children}
    </p>
  );
}

export function EmptyMessage({ children, className = "" }) {
  return <p className={`empty-message ${className}`}>{children}</p>;
}

export function HomeHero() {
  return (
    <section className="home-hero">
      <div className="home-hero-inner">
        <div className="home-hero-copy">
          <span className="eyebrow">ALFAS · LITERACIA EM SAÚDE</span>
          <h1>Conhecer a saúde.<br /><em>Cuidar de ti.</em></h1>
          <p>
            Um espaço para aprender, fazer perguntas e encontrar informação
            de confiança ao teu ritmo.
          </p>
          <div className="hero-actions">
            <Link className="button button-dark" to="/areas-de-saude">
              Explorar áreas <span aria-hidden="true">→</span>
            </Link>
            <Link className="hero-secondary-link" to="/agenda">Ver próximas atividades</Link>
          </div>
        </div>
        <div className="home-hero-art" role="img" aria-label="Ilustração abstrata sobre bem-estar">
          <div className="hero-art-circle circle-back" />
          <div className="hero-art-circle circle-front" />
          <div className="hero-art-blob"><span>bem<br />estar</span></div>
          <span className="hero-art-leaf leaf-one" aria-hidden="true" />
          <span className="hero-art-leaf leaf-two" aria-hidden="true" />
        </div>
      </div>
    </section>
  );
}

export function HomeQuote({ quote, eyebrow }) {
  return (
    <section className="home-quote">
      <span className="quote-mark" aria-hidden="true">“</span>
      <p>{quote}</p>
      {eyebrow && <span className="eyebrow">{eyebrow}</span>}
    </section>
  );
}