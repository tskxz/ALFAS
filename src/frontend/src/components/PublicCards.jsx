import { Link } from "react-router-dom";

export function HighlightCard({ item }) {
  return (
    <article className={`highlight-card tone-${item.tone}`}>
      <span className="highlight-number">{item.number}</span>
      <div>
        <h3>{item.title}</h3>
        <p>{item.description}</p>
      </div>
      <Link to={item.to}>{item.label} <span aria-hidden="true">↗</span></Link>
    </article>
  );
}

export function AreaCard({ area, index, toneFallback }) {
  const tone = area.accent || toneFallback[index % toneFallback.length];

  return (
    <article className={`area-card tone-${tone}`}>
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
  );
}

export function ArticleMeta({ topic, date }) {
  return (
    <div className="article-meta">
      {topic && <span className="topic-tag">{topic}</span>}
      {date && <span>{date}</span>}
    </div>
  );
}

export function FeaturedArticle({ article, formatDate }) {
  return (
    <article className={`featured-article tone-${article.accent || "lilac"}`}>
      <div className="featured-illustration" aria-hidden="true">
        <span className="featured-shape shape-large" />
        <span className="featured-shape shape-small" />
        <span className="featured-symbol">✳</span>
        <span className="featured-label">EM DESTAQUE</span>
      </div>
      <div className="featured-copy">
        <ArticleMeta
          topic={article.healtharea_title || "Saúde"}
          date={article.read_time || "Artigo"}
        />
        <h3>{article.title}</h3>
        <p>{article.description}</p>
        <div className="article-byline">
          <span>{article.author || "Equipa ALFAS"}</span>
          <span>{formatDate(article.news_date)}</span>
        </div>
        <a className="text-link" href="#todos-os-artigos">
          Continuar a explorar <span aria-hidden="true">→</span>
        </a>
      </div>
    </article>
  );
}

export function NewsCard({ article, index, toneFallback }) {
  const tone = article.accent || toneFallback[index % toneFallback.length];

  return (
    <article className={`news-card tone-${tone}`}>
      <div className="news-card-art" aria-hidden="true">
        <span>{["✳", "☾", "↗"][index % 3]}</span>
      </div>
      <div className="news-card-copy">
        <ArticleMeta
          topic={article.healtharea_title || "Saúde"}
          date={formatNewsDate(article.news_date)}
        />
        <h3>{article.title}</h3>
        <p>{article.description}</p>
        <span className="news-author">{article.author || "Equipa ALFAS"}</span>
      </div>
    </article>
  );
}

export function formatNewsDate(value) {
  if (!value) return "Data por anunciar";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Data por anunciar";
  return new Intl.DateTimeFormat("pt-PT", {
    day: "numeric",
    month: "long",
    year: "numeric",
  }).format(date);
}

export function ActivityCard({
  activity,
  favorite,
  onFavoriteToggle,
  favoritePending = false,
}) {
  const date = getActivityDate(activity.activity_datetime);

  return (
    <article className="activity-card">
      <div className="activity-date" aria-label={date ? date.toLocaleDateString("pt-PT") : "Data por anunciar"}>
        {date ? (
          <>
            <strong>{new Intl.DateTimeFormat("pt-PT", { day: "2-digit" }).format(date)}</strong>
            <span>{new Intl.DateTimeFormat("pt-PT", { month: "short" }).format(date).replace(".", "")}</span>
          </>
        ) : (
          <span className="date-tba">A anunciar</span>
        )}
      </div>
      <div className="activity-details">
        <div className="activity-heading">
          <div className="activity-meta">
            <span className={`event-type${activity.activity_type === "Workshop" ? " workshop" : ""}`}>
              {activity.activity_type || "Atividade"}
            </span>
            <span>{activity.healtharea_title || "Literacia em saúde"}</span>
          </div>
          {onFavoriteToggle && (
            <button
              type="button"
              className={`activity-favorite${favorite ? " is-favorite" : ""}`}
              aria-label={`${favorite ? "Remover" : "Adicionar"} ${activity.title} ${favorite ? "dos" : "aos"} favoritos`}
              aria-pressed={Boolean(favorite)}
              disabled={favoritePending}
              onClick={() => onFavoriteToggle(activity)}
            >
              <span aria-hidden="true">{favorite ? "★" : "☆"}</span>
            </button>
          )}
        </div>
        <h3>{activity.title}</h3>
        <p>{activity.description}</p>
        <div className="activity-bottom">
          <span>
            {date
              ? new Intl.DateTimeFormat("pt-PT", {
                  weekday: "long",
                  hour: "2-digit",
                  minute: "2-digit",
                }).format(date)
              : "Data por anunciar"}
            {activity.duration ? ` · ${activity.duration}` : ""}
          </span>
          {activity.url ? (
            <a href={activity.url} target="_blank" rel="noreferrer">
              Saber mais <span aria-hidden="true">↗</span>
            </a>
          ) : (
            <Link to="/registar">
              Saber mais <span aria-hidden="true">→</span>
            </Link>
          )}
        </div>
      </div>
    </article>
  );
}

export function getActivityDate(value) {
  if (!value) return null;
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
}