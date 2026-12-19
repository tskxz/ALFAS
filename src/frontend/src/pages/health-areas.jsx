import { Link } from "react-router-dom";
import { DataNotice, PageIntro, PublicLayout } from "../layouts/PublicLayout";
import { EmptyMessage, LoadingMessage, PageHero, SectionHeading } from "../components/PublicComponents";
import { AreaCard } from "../components/PublicCards";
import usePublicContent from "../hooks/usePublicContent";

export default function HealthAreas() {
  const { items: areas, loading, notice } = usePublicContent("healthAreas");

  return (
    <PublicLayout>
      <main id="main-content" className="content-page">
        <PageHero
          variant="areas-hero"
          intro={
            <PageIntro
              eyebrow="Aprender para cuidar"
              title={<>Saúde é um mundo.<br /><em>Vamos explorá-lo juntos</em></>}
              description="Informação clara e de confiança para compreenderes melhor o teu corpo, a tua mente e o teu bem-estar."
            />
          }
          art={
            <div className="hero-sticker" aria-hidden="true">
              <span>curiosidade</span>
              <strong>+</strong>
              <span>cuidado</span>
            </div>
          }
        />

        <section className="section-wrap areas-section" aria-labelledby="areas-heading">
          <DataNotice notice={notice} />
          <SectionHeading
            eyebrow="Escolhe por onde começar"
            title="Áreas para descobrir"
            id="areas-heading"
          />

          {loading ? (
            <LoadingMessage>A carregar áreas de saúde…</LoadingMessage>
          ) : areas.length ? (
            <div className="area-grid">
              {areas.map((area, index) => (
                <AreaCard
                  area={area}
                  index={index}
                  toneFallback={["lilac", "lime", "blue", "peach", "mint", "yellow"]}
                  key={area.id || area.title}
                />
              ))}
            </div>
          ) : (
            <EmptyMessage>Ainda não há áreas de saúde disponíveis.</EmptyMessage>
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
