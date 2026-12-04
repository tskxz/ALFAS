import { Link } from "react-router-dom";
import { DataNotice, PageIntro, PublicLayout } from "../components/PublicLayout";
import usePublicContent from "../hooks/usePublicContent";

function getActivityDate(value) {
  if (!value) return null;
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? null : date;
}

function ActivityCard({ activity }) {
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
        <div className="activity-meta">
          <span className={`event-type${activity.activity_type === "Workshop" ? " workshop" : ""}`}>
            {activity.activity_type || "Atividade"}
          </span>
          <span>{activity.healtharea_title || "Literacia em saúde"}</span>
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

export default function Agenda() {
  const { items: activities, loading, notice } = usePublicContent("activities");
  const sortedActivities = activities
    .filter((activity) => {
      const date = getActivityDate(activity.activity_datetime);
      return !date || date.getTime() >= Date.now();
    })
    .sort((a, b) => {
      const first = getActivityDate(a.activity_datetime)?.getTime() ?? Infinity;
      const second = getActivityDate(b.activity_datetime)?.getTime() ?? Infinity;
      return first - second;
    });

  return (
    <PublicLayout>
      <main id="main-content" className="content-page">
        <section className="page-hero agenda-hero">
          <div className="page-hero-inner">
            <PageIntro
              eyebrow="Aprender em conjunto"
              title={<>Marca na agenda.<br /><em>Guarda um lugar.</em></>}
              description="Webinars e workshops para fazer perguntas, experimentar ideias e aprender sobre saúde com outras pessoas."
            />
            <div className="calendar-art" aria-hidden="true">
              <div className="calendar-rings"><i /><i /></div>
              <div className="calendar-page">
                <span>PRÓXIMAS<br />SESSÕES</span>
                <strong>2027</strong>
                <div className="calendar-dots"><i /><i /><i /><i /><i /><i /><i /><i /><i /></div>
              </div>
              <span className="calendar-star">✳</span>
            </div>
          </div>
        </section>

        <section className="section-wrap agenda-section" aria-labelledby="agenda-heading">
          <DataNotice notice={notice} />
          <div className="section-heading">
            <div>
              <span className="eyebrow">Encontros para aprender</span>
              <h2 id="agenda-heading">Próximas atividades</h2>
            </div>
            <span className="article-count">{activities.length} atividades</span>
          </div>

          {loading ? (
            <p className="loading-message" role="status">A carregar agenda…</p>
          ) : sortedActivities.length ? (
            <div className="activity-list">
              {sortedActivities.map((activity) => (
                <ActivityCard key={activity.id || activity.title} activity={activity} />
              ))}
            </div>
          ) : (
            <div className="empty-agenda">
              <span aria-hidden="true">☼</span>
              <h3>Estamos a preparar os próximos encontros.</h3>
              <p>Volta em breve para descobrires novas atividades.</p>
            </div>
          )}
        </section>

        <section className="agenda-bottom">
          <div className="agenda-bottom-mark" aria-hidden="true">?</div>
          <div>
            <span className="eyebrow">Tens uma pergunta?</span>
            <h2>Aprender é melhor quando é partilhado.</h2>
            <p>Explora os temas de saúde e encontra o próximo encontro para ti.</p>
          </div>
          <Link className="button button-dark" to="/areas-de-saude">Explorar temas <span aria-hidden="true">→</span></Link>
        </section>
      </main>
    </PublicLayout>
  );
}
