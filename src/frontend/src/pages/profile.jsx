import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { PublicLayout, PageIntro } from "../components/PublicLayout";
import "../styles/css/profile.css";

const EMPTY_PROFILE = {
  name: "",
  email: "",
  birth_date: "",
  gender: { id: "", name: "" },
  schoolyear: { id: "", name: "" },
};

async function readJson(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "Ocorreu um erro. Tente novamente.");
  return data;
}

function Profile() {
  const navigate = useNavigate();
  const [profile, setProfile] = useState(EMPTY_PROFILE);
  const [schoolyears, setSchoolyears] = useState([]);
  const [genders, setGenders] = useState([]);
  const [form, setForm] = useState({ name: "", gender_id: "", schoolyear_id: "" });
  const [loading, setLoading] = useState(true);
  const [catalogsLoading, setCatalogsLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const token = sessionStorage.getItem("access_token");

  useEffect(() => {
    if (!token) {
      navigate("/login", { replace: true, state: { from: "/perfil" } });
      return;
    }

    let active = true;
    async function loadProfile() {
      setLoading(true);
      try {
        const headers = { Authorization: `Bearer ${token}` };
        const profileData = await readJson(await fetch("/api/users/profile", { headers }));
        if (!active) return;
        const loaded = profileData.profile;
        setProfile(loaded);
        setForm({
          name: loaded.name || "",
          gender_id: String(loaded.gender?.id || ""),
          schoolyear_id: String(loaded.schoolyear?.id || ""),
        });

        setCatalogsLoading(true);
        const catalogResults = await Promise.allSettled([
          fetch("/api/schoolyears").then(readJson),
          fetch("/api/genders").then(readJson),
        ]);
        if (!active) return;
        setCatalogsLoading(false);
        const [yearsResult, gendersResult] = catalogResults;
        if (yearsResult.status === "fulfilled" && Array.isArray(yearsResult.value)) {
          setSchoolyears(yearsResult.value);
        }
        if (gendersResult.status === "fulfilled" && Array.isArray(gendersResult.value)) {
          setGenders(gendersResult.value);
        }
        const catalogError = catalogResults.find((result) => result.status === "rejected");
        if (catalogError) {
          setFeedback({
            type: "error",
            text: `O perfil foi carregado, mas não foi possível carregar as opções de edição: ${catalogError.reason.message}`,
          });
        }
      } catch (error) {
        if (!active) return;
        if (/token|autentica|autoriz/i.test(error.message)) {
          sessionStorage.removeItem("access_token");
          navigate("/login", { replace: true, state: { from: "/perfil" } });
        } else {
          setFeedback({ type: "error", text: error.message });
        }
      } finally {
        if (active) setLoading(false);
      }
    }
    loadProfile();
    return () => { active = false; };
  }, [navigate, token]);

  function handleChange(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
    setFeedback(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFeedback(null);
    const name = form.name.trim();
    if (name.length < 2 || name.length > 255) {
      setFeedback({ type: "error", text: "O nome deve ter entre 2 e 255 caracteres." });
      return;
    }
    if (!form.gender_id || !form.schoolyear_id) {
      setFeedback({ type: "error", text: "Selecione o género e o ano de escolaridade." });
      return;
    }

    setSaving(true);
    try {
      const response = await fetch("/api/users/profile", {
        method: "PATCH",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
        body: JSON.stringify({
          name,
          gender_id: Number(form.gender_id),
          schoolyear_id: Number(form.schoolyear_id),
        }),
      });
      const data = await readJson(response);
      setProfile(data.profile);
      setForm({
        name: data.profile.name,
        gender_id: String(data.profile.gender.id),
        schoolyear_id: String(data.profile.schoolyear.id),
      });
      setFeedback({ type: "success", text: "Os teus dados foram atualizados com sucesso." });
    } catch (error) {
      setFeedback({ type: "error", text: error.message });
    } finally {
      setSaving(false);
    }
  }

  return (
    <PublicLayout>
      <main id="main-content" className="profile-page">
        <div className="profile-wrap">
          <PageIntro eyebrow="A TUA CONTA" title="Perfil" description="Consulta e atualiza os teus dados pessoais." />
          {loading ? (
            <div className="profile-state" role="status">A carregar os teus dados…</div>
          ) : feedback?.type === "error" && !profile.name ? (
            <div className="profile-state profile-error" role="alert">
              <p>{feedback.text}</p>
              <button type="button" className="profile-button" onClick={() => window.location.reload()}>Tentar novamente</button>
            </div>
          ) : (
            <section className="profile-card" aria-labelledby="profile-details-title">
              <div className="profile-card-heading">
                <div className="profile-avatar" aria-hidden="true">{profile.name.charAt(0).toUpperCase()}</div>
                <div><span className="eyebrow">DADOS PESSOAIS</span><h2 id="profile-details-title">A tua informação</h2></div>
              </div>
              <form className="profile-form" onSubmit={handleSubmit}>
                <label className="profile-field profile-field-wide">Nome completo
                  <input name="name" value={form.name} onChange={handleChange} required minLength={2} maxLength={255} autoComplete="name" />
                </label>
                <label className="profile-field">Email
                  <input type="email" value={profile.email} readOnly aria-describedby="email-note" />
                  <small id="email-note">O email não pode ser alterado nesta página.</small>
                </label>
                <label className="profile-field">Data de nascimento
                  <input type="date" value={profile.birth_date} readOnly />
                </label>
                <label className="profile-field">Género
                  <select name="gender_id" value={form.gender_id} onChange={handleChange} required>
                    <option value="" disabled>Selecionar</option>
                    {!genders.some((gender) => String(gender.id) === form.gender_id) && profile.gender?.id && (
                      <option value={profile.gender.id}>{profile.gender.name}</option>
                    )}
                    {genders.map((gender) => (
                      <option key={gender.id} value={gender.id}>{gender.gender}</option>
                    ))}
                  </select>
                </label>
                <label className="profile-field">Ano de escolaridade
                  <select name="schoolyear_id" value={form.schoolyear_id} onChange={handleChange} required>
                    <option value="" disabled>Selecionar</option>
                    {!schoolyears.some((year) => String(year.id) === form.schoolyear_id) && profile.schoolyear?.id && (
                      <option value={profile.schoolyear.id}>{profile.schoolyear.name}</option>
                    )}
                    {schoolyears.map((year) => <option key={year.id} value={year.id}>{year.schoolyear}</option>)}
                  </select>
                </label>
                {feedback && <div className={`profile-feedback ${feedback.type}`} role={feedback.type === "error" ? "alert" : "status"}>{feedback.text}</div>}
                <div className="profile-actions">
                  <Link className="profile-cancel" to="/">Voltar ao início</Link>
                  <button className="profile-button" type="submit" disabled={saving || catalogsLoading}>{saving ? "A guardar…" : catalogsLoading ? "A carregar opções…" : "Guardar alterações"}</button>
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
