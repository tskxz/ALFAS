import { Link } from "react-router-dom";
import { DataNotice, PageIntro, PublicLayout } from "../layouts/PublicLayout";
import { LoadingMessage, PageHero, SectionHeading } from "../components/PublicComponents";
import { ActivityCard, getActivityDate } from "../components/PublicCards";
import usePublicContent from "../hooks/usePublicContent";
import useActivityFavorites from "../hooks/useActivityFavorites";
import { getAccessToken } from "../services/api";

export default function Agenda() {
  const { items: activities, loading, notice } = usePublicContent("activities");
  const authenticated = Boolean(getAccessToken());
  const {
    items: favoriteActivities,
    loading: favoritesLoading,
    pendingIds,
    error: favoritesError,
    toggleFavorite,
  } = useActivityFavorites(authenticated);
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
        <PageHero
          variant="agenda-hero"
          intro={
            <PageIntro
              eyebrow="Aprender em conjunto"
              title={<>Marca na agenda.<br /><em>Guarda um lugar.</em></>}
              description="Webinars e workshops para fazer perguntas, experimentar ideias e aprender sobre saúde com outras pessoas."
            />
          }
          art={
            <div className="calendar-art" aria-hidden="true">
              <div className="calendar-rings"><i /><i /></div>
              <div className="calendar-page">
                <span>PRÓXIMAS<br />SESSÕES</span>
                <strong>2027</strong>
                <div className="calendar-dots"><i /><i /><i /><i /><i /><i /><i /><i /><i /></div>
              </div>
              <span className="calendar-star">✳</span>
            </div>
          }
        />

        <section className="section-wrap agenda-section" aria-labelledby="agenda-heading">
          <DataNotice notice={notice} />
          {favoritesError && (
            <div className="favorites-notice" role="alert">
              Não foi possível atualizar os favoritos: {favoritesError}
            </div>
          )}
          <SectionHeading
            eyebrow="Encontros para aprender"
            title="Próximas atividades"
            id="agenda-heading"
            aside={<span className="article-count">{activities.length} atividades</span>}
          />

          {loading ? (
            <LoadingMessage>A carregar agenda…</LoadingMessage>
          ) : sortedActivities.length ? (
            <div className="activity-list">
              {sortedActivities.map((activity) => (
                <ActivityCard
                  key={activity.id || activity.title}
                  activity={activity}
                  favorite={favoriteActivities.some((item) => item.id === activity.id)}
                  favoritePending={favoritesLoading || pendingIds.has(activity.id)}
                  onFavoriteToggle={authenticated ? toggleFavorite : undefined}
                />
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
