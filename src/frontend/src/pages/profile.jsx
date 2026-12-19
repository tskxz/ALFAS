import React from "react";
import { Link } from "react-router-dom";
import { PublicLayout, PageIntro } from "../layouts/PublicLayout";
import { useProfile } from "../hooks/useProfile";
import "../styles/css/pages/profile.css";

function Profile() {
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
                  <span className="eyebrow">DADOS PESSOAIS</span>
                  <h2 id="profile-details-title">A tua informação</h2>
                </div>
              </div>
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
            </section>
          )}
        </div>
      </main>
    </PublicLayout>
  );
}

export default Profile;
