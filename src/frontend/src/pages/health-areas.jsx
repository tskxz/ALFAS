import { Link } from "react-router-dom";
import { DataNotice, PageIntro, PublicLayout } from "../components/PublicLayout";
import usePublicContent from "../hooks/usePublicContent";

export default function HealthAreas() {
  const { items: areas, loading, notice } = usePublicContent("healthAreas");

  return (
    <PublicLayout>
      <main id="main-content" className="content-page">
        <section className="page-hero areas-hero">
          <div className="page-hero-inner">
            <PageIntro
              eyebrow="Aprender para cuidar"
              title={<>Saúde é um mundo.<br /><em>Vamos explorá-lo juntos.</em></>}
              description="Informação clara e de confiança para compreenderes melhor o teu corpo, a tua mente e o teu bem-estar."
            />
            <div className="hero-sticker" aria-hidden="true">
              <span>curiosidade</span>
              <strong>+</strong>
              <span>cuidado</span>
            </div>
          </div>
          <div className="hero-orbit orbit-one" aria-hidden="true" />
          <div className="hero-orbit orbit-two" aria-hidden="true" />
        </section>

        <section className="section-wrap areas-section" aria-labelledby="areas-heading">
          <DataNotice notice={notice} />
          <div className="section-heading">
            <div>
              <span className="eyebrow">Escolhe por onde começar</span>
              <h2 id="areas-heading">Áreas para descobrir</h2>
            </div>
            <p>Cada tema abre a porta a novas perguntas, ideias e formas de cuidar de ti.</p>
          </div>

          {loading ? (
            <p className="loading-message" role="status">A carregar áreas de saúde…</p>
          ) : areas.length ? (
            <div className="area-grid">
              {areas.map((area, index) => (
                <article
                  className={`area-card tone-${area.accent || ["lilac", "lime", "blue", "peach", "mint", "yellow"][index % 6]}`}
                  key={area.id || area.title}
                >
                  <div className="area-card-top">
                    <span className="area-icon" aria-hidden="true">{area.icon || "✦"}</span>
                    <span className="area-card-number">0{index + 1}</span>
                  </div>
                  <span className="area-subtitle">{area.subtitle || "Informação para o teu dia a dia"}</span>
                  <h3>{area.title}</h3>
                  <p>{area.description}</p>
                  <div className="area-card-bottom">
                    <span>{area.resource_count ? `${area.resource_count} conteúdos` : "Conteúdos informativos"}</span>
                    <Link
                      to={`/noticias?area=${area.id}`}
                      aria-label={`Explorar conteúdos sobre ${area.title}`}
                    >
                      <span aria-hidden="true">↗</span>
                    </Link>
                  </div>
                </article>
              ))}
            </div>
          ) : (
            <p className="empty-message">Ainda não há áreas de saúde disponíveis.</p>
          )}
        </section>

        <section className="explore-banner">
          <div>
            <span className="eyebrow">Continua a explorar</span>
            <h2>Há sempre algo novo para aprender.</h2>
          </div>
          <Link className="button button-light" to="/agenda">Ver próximas atividades <span aria-hidden="true">→</span></Link>
        </section>
      </main>
    </PublicLayout>
  );
}
