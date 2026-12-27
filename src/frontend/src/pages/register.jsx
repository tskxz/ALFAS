import React, { useState } from "react";
import { Link } from "react-router-dom";
import { apiFetch } from "../services/api";
import "../styles/css/pages/registration.css";

const SCHOOL_YEARS = Array.from({ length: 12 }, (_, index) => `${index + 1}.º ano`);
const COURSE_TYPES = ["Licenciatura", "Mestrado", "CTeSP"];

const initialForm = {
  name: "",
  email: "",
  birth_date: "",
  schoolyear: "",
  course_type: "",
  course_name: "",
  gender: "",
  password: "",
  confirmPassword: "",
  guardian_name: "",
  guardian_email: "",
  parental_consent: false,
};

function getAge(birthDate) {
  if (!birthDate) return null;

  const birth = new Date(`${birthDate}T00:00:00`);
  if (Number.isNaN(birth.getTime())) return null;

  const today = new Date();
  let age = today.getFullYear() - birth.getFullYear();
  const birthdayHasNotPassed =
    today.getMonth() < birth.getMonth() ||
    (today.getMonth() === birth.getMonth() && today.getDate() < birth.getDate());

  if (birthdayHasNotPassed) age -= 1;
  return age;
}

function validateForm(form, isMinor) {
  const passwordIsStrong =
    form.password.length >= 8 && /[A-Za-z]/.test(form.password) && /\d/.test(form.password);

  if (!passwordIsStrong) {
    return "A palavra-passe deve ter pelo menos 8 caracteres, uma letra e um número.";
  }

  if (form.password !== form.confirmPassword) {
    return "As palavras-passes não coincidem.";
  }

  if (
    isMinor &&
    (!form.guardian_name.trim() || !form.guardian_email || !form.parental_consent)
  ) {
    return "Preenche os dados do encarregado de educação e confirma a autorização.";
  }

  if (!form.schoolyear) {
    return "Seleciona o ano de escolaridade ou o tipo de curso.";
  }

  if (
    form.schoolyear === "Ensino superior" &&
    (!form.course_type || !form.course_name.trim())
  ) {
    return "Seleciona o tipo de curso e indica o nome do curso.";
  }

  return null;
}

function BrandMark() {
  return <div className="brand-mark">A</div>;
}

function RegistrationHeader() {
  return (
    <header className="form-header">
      <BrandMark />
      <span className="eyebrow">ALFAS · LITERACIA EM SAÚDE</span>
      <h1 id="register-title">Cria a tua conta</h1>
      <p>Junta-te à comunidade e começa a aprender.</p>
    </header>
  );
}

function RegistrationSuccess({ message }) {
  return (
    <main className="registration-page">
      <section className="registration-success-card" aria-labelledby="success-title">
        <BrandMark />
        <span className="eyebrow">ALFAS · LITERACIA EM SAÚDE</span>
        <div className="success-icon" aria-hidden="true">✓</div>
        <h1 id="success-title">Registo recebido</h1>
        <p>{message}</p>
        <p className="muted">Podes fechar esta página.</p>
        <Link className="registration-success-link" to="/login">
          Iniciar sessão
        </Link>
      </section>
    </main>
  );
}

function ParentalConsentVerification({
  requestId,
  guardianEmail,
  code,
  feedback,
  submitting,
  resending,
  onCodeChange,
  onSubmit,
  onResend,
}) {
  return (
    <main className="registration-page">
      <section className="registration-success-card verification-card" aria-labelledby="verification-title">
        <BrandMark />
        <span className="eyebrow">ALFAS · LITERACIA EM SAÚDE</span>
        <h1 id="verification-title">Confirmação do encarregado</h1>
        <p>
          O código de 8 dígitos é enviado para <strong>{guardianEmail}</strong>.
          Pede ao teu encarregado de educação que o introduza aqui para autorizar
          e ativar a conta.
        </p>

        <form className="verification-form" onSubmit={onSubmit}>
          <label className="field">
            Código de consentimento
            <input
              name="consent_code"
              type="text"
              inputMode="numeric"
              autoComplete="one-time-code"
              pattern="[0-9]{8}"
              maxLength={8}
              value={code}
              onChange={onCodeChange}
              placeholder="00000000"
              aria-describedby="consent-code-hint"
              required
            />
            <small id="consent-code-hint">O código tem 8 dígitos e é enviado por email.</small>
          </label>

          {feedback && (
            <div className={`feedback ${feedback.type}`} role="alert">
              {feedback.text}
            </div>
          )}

          <button className="submit-button" type="submit" disabled={submitting || resending}>
            {submitting ? "A validar…" : "Validar consentimento"}
          </button>
        </form>

        <button
          className="resend-code-button"
          type="button"
          onClick={onResend}
          disabled={submitting || resending}
        >
          {resending ? "A enviar…" : "Reenviar código"}
        </button>
        <p className="muted">Referência do pedido: {requestId}</p>
      </section>
    </main>
  );
}

function ProfileFields({ form, onChange }) {
  const isHigherEducation = form.schoolyear === "Ensino superior";

  return (
    <div className="form-grid">
      <label className="field full">
        Nome completo
        <input
          name="name"
          autoComplete="name"
          value={form.name}
          onChange={onChange}
          required
          minLength={2}
          placeholder="O teu nome"
        />
      </label>

      <label className="field full">
        Email
        <input
          name="email"
          type="email"
          autoComplete="email"
          value={form.email}
          onChange={onChange}
          required
          placeholder="nome@exemplo.pt"
        />
      </label>

      <label className="field">
        Data de nascimento
        <input
          name="birth_date"
          type="date"
          autoComplete="bday"
          value={form.birth_date}
          onChange={onChange}
          required
          max={new Date().toISOString().slice(0, 10)}
        />
      </label>

      <label className="field">
        Ano de escolaridade
        <select name="schoolyear" value={form.schoolyear} onChange={onChange} required>
          <option value="" disabled>Selecionar</option>
          {SCHOOL_YEARS.map((year) => (
            <option key={year} value={year}>{year}</option>
          ))}
          <option value="Ensino superior">Ensino superior</option>
        </select>
      </label>

      {isHigherEducation && (
        <>
          <label className="field">
            Tipo de curso
            <select name="course_type" value={form.course_type} onChange={onChange} required>
              <option value="" disabled>Selecionar</option>
              {COURSE_TYPES.map((courseType) => (
                <option key={courseType} value={courseType}>{courseType}</option>
              ))}
            </select>
          </label>

          {form.course_type && (
            <label className="field full">
              Nome do curso
              <input
                name="course_name"
                value={form.course_name}
                onChange={onChange}
                required
                maxLength={255}
                placeholder="Ex.: Engenharia Informática"
              />
            </label>
          )}
        </>
      )}

      <label className="field">
        Género
        <select name="gender" value={form.gender} onChange={onChange} required>
          <option value="" disabled>Selecionar</option>
          <option value="Feminino">Feminino</option>
          <option value="Masculino">Masculino</option>
          <option value="Outro">Outro</option>
        </select>
      </label>

      <label className="field">
        Palavra-passe
        <input
          name="password"
          type="password"
          autoComplete="new-password"
          value={form.password}
          onChange={onChange}
          required
          minLength={8}
          placeholder="Mínimo de 8 caracteres"
          aria-describedby="password-hint"
        />
        <small id="password-hint">Pelo menos 8 caracteres, uma letra e um número.</small>
      </label>

      <label className="field">
        Confirmar palavra-passe
        <input
          name="confirmPassword"
          type="password"
          autoComplete="new-password"
          value={form.confirmPassword}
          onChange={onChange}
          required
          placeholder="Repete a palavra-passe"
        />
      </label>
    </div>
  );
}

function GuardianFields({ form, onChange }) {
  return (
    <section className="guardian-panel" aria-labelledby="guardian-title">
      <div className="panel-heading">
        <span className="panel-icon" aria-hidden="true">i</span>
        <div>
          <h2 id="guardian-title">Autorização do encarregado de educação</h2>
          <p>Como tens menos de 18 anos, precisamos da autorização do teu encarregado de educação.</p>
        </div>
      </div>

      <div className="form-grid">
        <label className="field">
          Nome do encarregado
          <input
            name="guardian_name"
            autoComplete="name"
            value={form.guardian_name}
            onChange={onChange}
            required
          />
        </label>

        <label className="field">
          Email do encarregado
          <input
            name="guardian_email"
            type="email"
            autoComplete="email"
            value={form.guardian_email}
            onChange={onChange}
            required
            placeholder="encarregado@exemplo.pt"
          />
        </label>
      </div>

      <label className="consent-check">
        <input
          type="checkbox"
          name="parental_consent"
          checked={form.parental_consent}
          onChange={onChange}
          required
        />
        <span>Confirmo que o meu encarregado de educação autorizou a criação desta conta.</span>
      </label>
    </section>
  );
}

export default function Register() {
  const [form, setForm] = useState(initialForm);
  const [feedback, setFeedback] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [consentRequestId, setConsentRequestId] = useState(null);
  const [consentCode, setConsentCode] = useState("");
  const [consentSubmitting, setConsentSubmitting] = useState(false);
  const [resendingCode, setResendingCode] = useState(false);

  const age = getAge(form.birth_date);
  const isMinor = age !== null && age < 18;
  const isHigherEducation = form.schoolyear === "Ensino superior";

  function handleChange(event) {
    const { name, value, checked, type } = event.target;
    setForm((currentForm) => ({
      ...currentForm,
      [name]: type === "checkbox" ? checked : value,
      ...(name === "schoolyear" && value !== "Ensino superior"
        ? { course_type: "", course_name: "" }
        : {}),
    }));
    setFeedback(null);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFeedback(null);

    const validationError = validateForm(form, isMinor);
    if (validationError) {
      setFeedback({ type: "error", text: validationError });
      return;
    }

    setSubmitting(true);

    try {
      const response = await apiFetch("/api/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: form.name.trim(),
          email: form.email.trim(),
          birth_date: form.birth_date,
          schoolyear: isHigherEducation ? form.course_type : form.schoolyear,
          course_name: isHigherEducation ? form.course_name.trim() : null,
          gender: form.gender,
          password: form.password,
          guardian_name: isMinor ? form.guardian_name.trim() : null,
          guardian_email: isMinor ? form.guardian_email.trim() : null,
          parental_consent: isMinor ? form.parental_consent : false,
        }),
      });

      const data = await response.json().catch(() => ({}));
      const requestId = data.consent_request?.id ?? data.consent_request_id;
      if (Number.isInteger(requestId) && requestId > 0) {
        setConsentRequestId(requestId);
      }
      if (!response.ok) {
        throw new Error(data.error || "Não foi possível concluir o registo. Tenta novamente.");
      }

      if (Number.isInteger(data.consent_request?.id)) {
        setFeedback({
          type: "success",
          text: data.message || "Pedido de consentimento parental enviado.",
        });
      } else {
        setSubmitted(true);
        setFeedback({ type: "success", text: data.message || "Registo concluído com sucesso." });
      }
    } catch (error) {
      setFeedback({
        type: "error",
        text: error.message || "Não foi possível ligar ao servidor. Tenta novamente.",
      });
    } finally {
      setSubmitting(false);
    }
  }

  async function handleConsentSubmit(event) {
    event.preventDefault();
    setFeedback(null);

    if (!/^\d{8}$/.test(consentCode)) {
      setFeedback({ type: "error", text: "Introduz o código de 8 dígitos recebido por email." });
      return;
    }

    setConsentSubmitting(true);
    try {
      const response = await apiFetch("/api/parental-consent/respond", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          request_id: consentRequestId,
          code: consentCode,
          decision: "granted",
        }),
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.error || "Não foi possível validar o consentimento. Tenta novamente.");
      }

      setSubmitted(true);
      setFeedback({
        type: "success",
        text: "Consentimento confirmado. O registo está ativo e já podes iniciar sessão.",
      });
    } catch (error) {
      setFeedback({
        type: "error",
        text: error.message || "Não foi possível ligar ao servidor. Tenta novamente.",
      });
    } finally {
      setConsentSubmitting(false);
    }
  }

  async function handleResendCode() {
    setFeedback(null);
    setResendingCode(true);
    try {
      const response = await apiFetch(`/api/parental-consent/${consentRequestId}/resend`, {
        method: "POST",
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.error || "Não foi possível reenviar o código. Tenta novamente.");
      }
      setFeedback({
        type: "success",
        text: data.message || "Novo código enviado para o email do encarregado.",
      });
    } catch (error) {
      setFeedback({
        type: "error",
        text: error.message || "Não foi possível ligar ao servidor. Tenta novamente.",
      });
    } finally {
      setResendingCode(false);
    }
  }

  if (submitted) {
    return <RegistrationSuccess message={feedback?.text} />;
  }

  if (consentRequestId) {
    return (
      <ParentalConsentVerification
        requestId={consentRequestId}
        guardianEmail={form.guardian_email}
        code={consentCode}
        feedback={feedback}
        submitting={consentSubmitting}
        resending={resendingCode}
        onCodeChange={(event) => setConsentCode(event.target.value.replace(/\D/g, "").slice(0, 8))}
        onSubmit={handleConsentSubmit}
        onResend={handleResendCode}
      />
    );
  }

  return (
    <main className="registration-page">
      <section className="registration-card" aria-labelledby="register-title">
        <div className="registration-form-panel">
          <RegistrationHeader />

          <form onSubmit={handleSubmit} noValidate>
            <ProfileFields form={form} onChange={handleChange} />

            {isMinor && <GuardianFields form={form} onChange={handleChange} />}

            {feedback && (
              <div className={`feedback ${feedback.type}`} role="alert">
                {feedback.text}
              </div>
            )}

            <button className="submit-button" type="submit" disabled={submitting}>
              {submitting ? "A criar conta…" : "Criar conta"}
              <span aria-hidden="true">→</span>
            </button>

            <p className="legal-note">
              Ao criar conta, confirma que os dados fornecidos são corretos.
            </p>
          </form>

          <p className="registration-login">
            Já tens conta? <Link to="/login">Entrar</Link>
          </p>
        </div>

        <aside className="registration-note" aria-label="Sobre o ALFAS">
          <div className="registration-note-icon" aria-hidden="true">✦</div>
          <h2>Aprender com confiança</h2>
          <p>
            Cria a tua conta para explorar conteúdos de saúde e acompanhar o teu
            progresso, ao teu ritmo.
          </p>
          <div className="registration-note-decoration" aria-hidden="true">
            <span />
            <span />
            <span />
          </div>
        </aside>
      </section>

      <footer className="page-footer">Aprender hoje para cuidar melhor amanhã.</footer>
    </main>
  );
}
