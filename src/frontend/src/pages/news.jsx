import { Link, useSearchParams } from "react-router-dom";
import { DataNotice, PageIntro, PublicLayout } from "../components/PublicLayout";
import usePublicContent from "../hooks/usePublicContent";

function formatDate(value) {
  if (!value) return "Data por anunciar";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Data por anunciar";
  return new Intl.DateTimeFormat("pt-PT", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(date);
}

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
        <section className="page-hero news-hero">
          <div className="page-hero-inner">
            <PageIntro
              eyebrow="Ideias que fazem bem"
              title={<>Informação para<br /><em>te manter a par.</em></>}
              description="Notícias, explicações e boas conversas sobre saúde — escolhidas para te ajudar a perceber o que importa."
            />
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
          </div>
        </section>

        <section className="section-wrap news-section" aria-labelledby="news-heading">
          <DataNotice notice={notice} />
          <div className="section-heading">
            <div>
              <span className="eyebrow">Do nosso espaço editorial</span>
              <h2 id="news-heading">Lê, descobre, partilha</h2>
            </div>
            <span className="article-count">{visibleNews.length} artigos</span>
          </div>

          {loading ? (
            <p className="loading-message" role="status">A carregar notícias…</p>
          ) : !visibleNews.length ? (
            <p className="empty-message">
              {areaId
                ? "Ainda não há notícias publicadas nesta área de saúde."
                : "Ainda não há notícias para mostrar."}
            </p>
          ) : (
            <>
              {featured && (
                <article className={`featured-article tone-${featured.accent || "lilac"}`}>
                  <div className="featured-illustration" aria-hidden="true">
                    <span className="featured-shape shape-large" />
                    <span className="featured-shape shape-small" />
                    <span className="featured-symbol">✳</span>
                    <span className="featured-label">EM DESTAQUE</span>
                  </div>
                  <div className="featured-copy">
                    <div className="article-meta">
                      <span className="topic-tag">{featured.healtharea_title || "Saúde"}</span>
                      <span>{featured.read_time || "Artigo"}</span>
                    </div>
                    <h3>{featured.title}</h3>
                    <p>{featured.description}</p>
                    <div className="article-byline">
                      <span>{featured.author || "Equipa ALFAS"}</span>
                      <span>{formatDate(featured.news_date)}</span>
                    </div>
                    <a className="text-link" href="#todos-os-artigos">
                      Continuar a explorar <span aria-hidden="true">→</span>
                    </a>
                  </div>
                </article>
              )}

              {articles.length > 0 && (
                <div className="news-list" id="todos-os-artigos">
                  {articles.map((article, index) => (
                    <article
                      className={`news-card tone-${article.accent || ["lime", "blue", "peach"][index % 3]}`}
                      key={article.id || article.title}
                    >
                      <div className="news-card-art" aria-hidden="true">
                        <span>{["✳", "☾", "↗"][index % 3]}</span>
                      </div>
                      <div className="news-card-copy">
                        <div className="article-meta">
                          <span className="topic-tag">{article.healtharea_title || "Saúde"}</span>
                          <span>{formatDate(article.news_date)}</span>
                        </div>
                        <h3>{article.title}</h3>
                        <p>{article.description}</p>
                        <span className="news-author">{article.author || "Equipa ALFAS"}</span>
                      </div>
                    </article>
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
