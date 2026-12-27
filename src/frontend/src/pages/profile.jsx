import React, { useState } from "react";
import { Link } from "react-router-dom";
import { PublicLayout, PageIntro } from "../layouts/PublicLayout";
import { useProfile } from "../hooks/useProfile";
import useActivityFavorites from "../hooks/useActivityFavorites";
import { getAccessToken } from "../services/api";
import { ActivityCard } from "../components/PublicCards";
import "../styles/css/pages/profile.css";

function Profile() {
  const [activeTab, setActiveTab] = useState("details");
  const {
    items: favoriteActivities,
    loading: favoritesLoading,
    pendingIds,
    error: favoritesError,
    toggleFavorite,
  } = useActivityFavorites(Boolean(getAccessToken()));
  const {
    profile,
    schoolyears,
    genders,
    form,
    loading,
    catalogsLoading,
    saving,
    feedback,
    handleChange,
    handleSubmit,
  } = useProfile();

  function handleTabKeyDown(event) {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;

    event.preventDefault();
    const nextTab = event.currentTarget.id === "profile-tab-details"
      ? "favorites"
      : "details";
    setActiveTab(nextTab);
    document.getElementById(`profile-tab-${nextTab}`)?.focus();
  }

  return (
    <PublicLayout>
      <main id="main-content" className="profile-page">
        <div className="profile-wrap">
          <PageIntro
            eyebrow="A TUA CONTA"
            title="Perfil"
            description="Consulta e atualiza os teus dados pessoais."
          />
          {loading ? (
            <div className="profile-state" role="status">A carregar os teus dados…</div>
          ) : feedback?.type === "error" && !profile.name ? (
            <div className="profile-state profile-error" role="alert">
              <p>{feedback.text}</p>
              <button
                type="button"
                className="profile-button"
                onClick={() => window.location.reload()}
              >
                Tentar novamente
              </button>
            </div>
          ) : (
            <section className="profile-card" aria-labelledby="profile-details-title">
              <div className="profile-card-heading">
                <div className="profile-avatar" aria-hidden="true">
                  {profile.name.charAt(0).toUpperCase()}
                </div>
                <div>
                  <span className="eyebrow">
                    {activeTab === "details" ? "DADOS PESSOAIS" : "ATIVIDADES GUARDADAS"}
                  </span>
                  <h2 id="profile-details-title">
                    {activeTab === "details" ? "A tua informação" : "As tuas atividades favoritas"}
                  </h2>
                </div>
              </div>
              <div className="profile-tabs" role="tablist" aria-label="Secções do perfil">
                <button
                  id="profile-tab-details"
                  type="button"
                  role="tab"
                  aria-selected={activeTab === "details"}
                  aria-controls="profile-panel-details"
                  tabIndex={activeTab === "details" ? 0 : -1}
                  className={activeTab === "details" ? "active" : ""}
                  onClick={() => setActiveTab("details")}
                  onKeyDown={handleTabKeyDown}
                >
                  Dados pessoais
                </button>
                <button
                  id="profile-tab-favorites"
                  type="button"
                  role="tab"
                  aria-selected={activeTab === "favorites"}
                  aria-controls="profile-panel-favorites"
                  tabIndex={activeTab === "favorites" ? 0 : -1}
                  className={activeTab === "favorites" ? "active" : ""}
                  onClick={() => setActiveTab("favorites")}
                  onKeyDown={handleTabKeyDown}
                >
                  Favoritos
                </button>
              </div>
              <div
                id="profile-panel-details"
                role="tabpanel"
                aria-labelledby="profile-tab-details"
                hidden={activeTab !== "details"}
              >
                  <form className="profile-form" onSubmit={handleSubmit}>
                    <label className="profile-field profile-field-wide">
                      Nome completo
                      <input
                        name="name"
                        value={form.name}
                        onChange={handleChange}
                        required
                        minLength={2}
                        maxLength={255}
                        autoComplete="name"
                      />
                    </label>
                    <label className="profile-field">
                      Email
                      <input
                        type="email"
                        value={profile.email}
                        readOnly
                        aria-describedby="email-note"
                      />
                      <small id="email-note">O email não pode ser alterado nesta página.</small>
                    </label>
                    <label className="profile-field">
                      Data de nascimento
                      <input type="date" value={profile.birth_date} readOnly />
                    </label>
                    <label className="profile-field">
                      Género
                      <select
                        name="gender_id"
                        value={form.gender_id}
                        onChange={handleChange}
                        required
                      >
                        <option value="" disabled>Selecionar</option>
                        {!genders.some((gender) => String(gender.id) === form.gender_id) &&
                          profile.gender?.id && (
                            <option value={profile.gender.id}>{profile.gender.name}</option>
                          )}
                        {genders.map((gender) => (
                          <option key={gender.id} value={gender.id}>{gender.gender}</option>
                        ))}
                      </select>
                    </label>
                    <label className="profile-field">
                      Ano de escolaridade
                      <select
                        name="schoolyear_id"
                        value={form.schoolyear_id}
                        onChange={handleChange}
                        required
                      >
                        <option value="" disabled>Selecionar</option>
                        {!schoolyears.some((year) => String(year.id) === form.schoolyear_id) &&
                          profile.schoolyear?.id && (
                            <option value={profile.schoolyear.id}>{profile.schoolyear.name}</option>
                          )}
                        {schoolyears.map((year) => (
                          <option key={year.id} value={year.id}>{year.schoolyear}</option>
                        ))}
                      </select>
                    </label>
                    {feedback && (
                      <div
                        className={`profile-feedback ${feedback.type}`}
                        role={feedback.type === "error" ? "alert" : "status"}
                      >
                        {feedback.text}
                      </div>
                    )}
                    <div className="profile-actions">
                      <Link className="profile-cancel" to="/">Voltar ao início</Link>
                      <button
                        className="profile-button"
                        type="submit"
                        disabled={saving || catalogsLoading}
                      >
                        {saving
                          ? "A guardar…"
                          : catalogsLoading
                            ? "A carregar opções…"
                            : "Guardar alterações"}
                      </button>
                    </div>
                  </form>
              </div>
              <div
                id="profile-panel-favorites"
                role="tabpanel"
                aria-labelledby="profile-tab-favorites"
                hidden={activeTab !== "favorites"}
              >
                  {favoritesError && (
                    <div className="profile-feedback error" role="alert">
                      Não foi possível carregar ou atualizar os favoritos: {favoritesError}
                    </div>
                  )}
                  {favoritesLoading ? (
                    <div className="profile-state" role="status">A carregar os teus favoritos…</div>
                  ) : favoritesError && !favoriteActivities.length ? (
                    <div className="profile-state">
                      Não foi possível obter a lista de favoritos. Tenta recarregar a página.
                    </div>
                  ) : favoriteActivities.length ? (
                    <div className="activity-list profile-favorites-list">
                      {favoriteActivities.map((activity) => (
                        <ActivityCard
                          key={activity.id}
                          activity={activity}
                          favorite
                          favoritePending={pendingIds.has(activity.id)}
                          onFavoriteToggle={toggleFavorite}
                        />
                      ))}
                    </div>
                  ) : (
                    <div className="profile-state">
                      Ainda não guardaste nenhuma atividade. Explora a agenda para encontrar uma.
                      <p><Link to="/agenda">Ver agenda</Link></p>
                    </div>
                  )}
                </div>
            </section>
          )}
        </div>
      </main>
    </PublicLayout>
  );
}

export default Profile;
