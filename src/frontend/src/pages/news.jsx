import { Link, useSearchParams } from "react-router-dom";
import { DataNotice, PageIntro, PublicLayout } from "../layouts/PublicLayout";
import { EmptyMessage, LoadingMessage, PageHero, SectionHeading } from "../components/PublicComponents";
import { FeaturedArticle, formatNewsDate, NewsCard } from "../components/PublicCards";
import usePublicContent from "../hooks/usePublicContent";

export default function News() {
  const { items: news, loading, notice } = usePublicContent("news");
  const [searchParams] = useSearchParams();
  const areaId = searchParams.get("area");
  const visibleNews = areaId
    ? news.filter((article) => String(article.healtharea_id) === areaId)
    : news;
  const featured = visibleNews.find((article) => article.featured) || visibleNews[0];
  const articles = visibleNews.filter((article) => article !== featured);

  return (
    <PublicLayout>
      <main id="main-content" className="content-page">
        <PageHero
          variant="news-hero"
          intro={
            <PageIntro
              eyebrow="Ideias que fazem bem"
              title={<>Informação para<br /><em>te manter a par</em></>}
              description="Notícias, explicações e boas conversas sobre saúde escolhidas para te ajudar a perceber o que importa."
            />
          }
          art={
            <div className="news-hero-art" aria-hidden="true">
              <span className="news-art-sun" />
              <span className="news-art-card card-back" />
              <span className="news-art-card card-front">
                <i />
                <i />
                <i />
              </span>
              <span className="news-art-spark">✳</span>
            </div>
          }
        />

        <section className="section-wrap news-section" aria-labelledby="news-heading">
          <DataNotice notice={notice} />
          <SectionHeading
            eyebrow="Do nosso espaço editorial"
            title="Lê, descobre, partilha"
            id="news-heading"
            aside={<span className="article-count">{visibleNews.length} artigos</span>}
          />

          {loading ? (
            <LoadingMessage>A carregar notícias…</LoadingMessage>
          ) : !visibleNews.length ? (
            <EmptyMessage>
              {areaId
                ? "Ainda não há notícias publicadas nesta área de saúde."
                : "Ainda não há notícias para mostrar."}
            </EmptyMessage>
          ) : (
            <>
              {featured && (
                <FeaturedArticle article={featured} formatDate={formatNewsDate} />
              )}

              {articles.length > 0 && (
                <div className="news-list" id="todos-os-artigos">
                  {articles.map((article, index) => (
                    <NewsCard
                      article={article}
                      index={index}
                      toneFallback={["lime", "blue", "peach"]}
                      key={article.id || article.title}
                    />
                  ))}
                </div>
              )}
            </>
          )}
        </section>

        <section className="newsletter-note">
          <span className="newsletter-icon" aria-hidden="true">✦</span>
          <div>
            <span className="eyebrow">A tua curiosidade merece espaço</span>
            <h2>Explora também as nossas áreas de saúde.</h2>
          </div>
          <Link className="text-link" to="/areas-de-saude">Ver áreas <span aria-hidden="true">→</span></Link>
        </section>
      </main>
    </PublicLayout>
  );
}
