import { Link } from "react-router-dom";
import { PublicLayout } from "../components/PublicLayout";

const highlights = [
  {
    number: "01",
    title: "Áreas de saúde",
    description: "Explora temas importantes para o teu bem-estar, com informação clara e acessível.",
    to: "/areas-de-saude",
    label: "Descobrir temas",
    tone: "lilac",
  },
  {
    number: "02",
    title: "Notícias",
    description: "Lê artigos e ideias que ajudam a compreender melhor a saúde e o dia a dia.",
    to: "/noticias",
    label: "Ler artigos",
    tone: "lime",
  },
  {
    number: "03",
    title: "Agenda",
    description: "Encontra webinars e workshops para aprender, conversar e participar.",
    to: "/agenda",
    label: "Ver atividades",
    tone: "blue",
  },
];

export default function Home() {
  return (
    <PublicLayout>
      <main id="main-content">
        <section className="home-hero">
          <div className="home-hero-inner">
            <div className="home-hero-copy">
              <span className="eyebrow">ALFAS · LITERACIA EM SAÚDE</span>
              <h1>Conhecer a saúde.<br /><em>Cuidar de ti.</em></h1>
              <p>
                Um espaço para aprender, fazer perguntas e encontrar informação
                de confiança — ao teu ritmo.
              </p>
              <div className="hero-actions">
                <Link className="button button-dark" to="/areas-de-saude">
                  Explorar áreas <span aria-hidden="true">→</span>
                </Link>
                <Link className="hero-secondary-link" to="/agenda">Ver próximas atividades</Link>
              </div>
              <div className="home-proof">
                <span className="proof-mark" aria-hidden="true">✦</span>
                <span>Conteúdos para aprender com confiança</span>
              </div>
            </div>
            <div className="home-hero-art" role="img" aria-label="Ilustração abstrata sobre bem-estar">
              <div className="hero-art-circle circle-back" />
              <div className="hero-art-circle circle-front" />
              <div className="hero-art-blob"><span>bem<br />estar</span></div>
              <span className="hero-art-leaf leaf-one" aria-hidden="true">✳</span>
              <span className="hero-art-leaf leaf-two" aria-hidden="true">✦</span>
              <span className="hero-art-caption">o teu espaço<br />para crescer</span>
            </div>
          </div>
          <div className="hero-bottom-note"><span /> Informação clara, para escolhas mais conscientes.</div>
        </section>

        <section className="section-wrap home-discover" aria-labelledby="discover-heading">
          <div className="section-heading">
            <div>
              <span className="eyebrow">O que podes encontrar</span>
              <h2 id="discover-heading">Começa pela tua curiosidade</h2>
            </div>
            <p>Saúde também se aprende. Explora os nossos espaços públicos de informação.</p>
          </div>
          <div className="highlight-grid">
            {highlights.map((item) => (
              <article className={`highlight-card tone-${item.tone}`} key={item.number}>
                <span className="highlight-number">{item.number}</span>
                <div>
                  <h3>{item.title}</h3>
                  <p>{item.description}</p>
                </div>
                <Link to={item.to}>{item.label} <span aria-hidden="true">↗</span></Link>
              </article>
            ))}
          </div>
        </section>

        <section className="home-quote">
          <span className="quote-mark" aria-hidden="true">“</span>
          <p>Perceber melhor a saúde é o primeiro passo para cuidar melhor de nós.</p>
          <span className="eyebrow">Aprender hoje para cuidar melhor amanhã</span>
        </section>
      </main>
    </PublicLayout>
  );
}