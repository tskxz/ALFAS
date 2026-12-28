import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { PublicLayout } from "../layouts/PublicLayout";
import {
  completeResourceLevel,
  getPublicResources,
  getResourceLearning,
  getResourceQuiz,
  submitResourceQuiz,
} from "../services/resourceLearning";
import "../styles/css/pages/resources.css";

const STATUS_LABELS = {
  available: "Disponível",
  completed: "Concluído",
  blocked: "Bloqueado",
};

function StatusBadge({ status }) {
  return (
    <span className={`learning-status ${status}`}>
      {STATUS_LABELS[status] || status}
    </span>
  );
}

export function ResourceCatalog() {
  const [resources, setResources] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let cancelled = false;

    getPublicResources()
      .then(({ items }) => {
        if (!cancelled) setResources(items);
      })
      .catch((requestError) => {
        if (!cancelled) setError(requestError.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <PublicLayout>
      <main id="main-content" className="learning-page">
        <div className="learning-wrap">
          <span className="eyebrow">Aprendizagem</span>
          <h1>Recursos formativos</h1>
          <p className="learning-intro">
            Escolhe um recurso. O diagnóstico desbloqueia o conteúdo e o
            questionário final fica disponível quando terminares os níveis.
          </p>

          {loading && <p role="status">A carregar recursos…</p>}
          {error && <p className="learning-feedback error" role="alert">{error}</p>}
          {!loading && !error && resources.length === 0 && (
            <p className="learning-empty">Ainda não existem recursos publicados.</p>
          )}

          <div className="resource-grid">
            {resources.map((resource) => (
              <article className="resource-card" key={resource.id}>
                <span className="eyebrow">{resource.healtharea_title}</span>
                <h2>{resource.name}</h2>
                <p>{resource.description}</p>
                <Link className="learning-button" to={`/recursos/${resource.id}`}>
                  Abrir recurso <span aria-hidden="true">→</span>
                </Link>
              </article>
            ))}
          </div>
        </div>
      </main>
    </PublicLayout>
  );
}

export function ResourceLearning() {
  const { resourceId } = useParams();
  const [learning, setLearning] = useState(null);
  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [feedback, setFeedback] = useState("");

  async function refreshProgress() {
    const progress = await getResourceLearning(resourceId);
    setLearning(progress);
  }

  useEffect(() => {
    let cancelled = false;

    getResourceLearning(resourceId)
      .then((progress) => {
        if (!cancelled) setLearning(progress);
      })
      .catch((requestError) => {
        if (!cancelled) setError(requestError.message);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [resourceId]);

  async function startQuiz(kind) {
    setBusy(true);
    setFeedback("");
    setError("");
    setResult(null);
    try {
      const response = await getResourceQuiz(resourceId, kind);
      setQuiz(response.quiz);
      setAnswers({});
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  async function markLevelComplete(levelId) {
    setBusy(true);
    setFeedback("");
    setError("");
    try {
      await completeResourceLevel(resourceId, levelId);
      await refreshProgress();
      setFeedback("Progresso guardado.");
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  async function handleQuizSubmit(event) {
    event.preventDefault();
    const submittedAnswers = quiz.questions.map((question) => ({
      question_id: question.id,
      answer_id: Number(answers[question.id]),
    }));
    if (submittedAnswers.some((answer) => !answer.answer_id)) {
      setError("Responde a todas as perguntas antes de submeter.");
      return;
    }

    setBusy(true);
    setError("");
    setFeedback("");
    try {
      const response = await submitResourceQuiz(
        resourceId,
        quiz.type === "Diagnóstico" ? "diagnostic" : "final",
        submittedAnswers,
      );
      setResult(response.result);
      setQuiz(null);
      await refreshProgress();
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <PublicLayout>
      <main id="main-content" className="learning-page">
        <div className="learning-wrap">
          <Link className="learning-back" to="/recursos">← Todos os recursos</Link>
          {loading && <p role="status">A carregar progresso…</p>}
          {error && <p className="learning-feedback error" role="alert">{error}</p>}
          {feedback && <p className="learning-feedback success" role="status">{feedback}</p>}

          {learning && (
            <>
              <header className="learning-header">
                <span className="eyebrow">Percurso formativo</span>
                <h1>{learning.resource.name}</h1>
                <p>
                  Responde ao diagnóstico para desbloquear o conteúdo. Depois
                  de concluíres todos os níveis, poderás responder ao questionário final.
                </p>
              </header>

              <section className="learning-steps" aria-label="Estado do recurso">
                <article className="learning-step">
                  <div>
                    <h2>1. Diagnóstico</h2>
                    <p>A avaliação inicial desbloqueia o conteúdo.</p>
                  </div>
                  <StatusBadge status={learning.status.diagnostic} />
                  {learning.status.diagnostic === "available" && (
                    <button
                      className="learning-button"
                      type="button"
                      disabled={busy}
                      onClick={() => startQuiz("diagnostic")}
                    >
                      Responder
                    </button>
                  )}
                </article>

                <article className="learning-step">
                  <div>
                    <h2>2. Conteúdo</h2>
                    <p>Conclui os níveis pela ordem apresentada.</p>
                  </div>
                  <StatusBadge status={learning.status.content} />
                </article>

                <article className="learning-step">
                  <div>
                    <h2>3. Questionário final</h2>
                    <p>Disponível após concluíres todos os níveis.</p>
                  </div>
                  <StatusBadge status={learning.status.final} />
                  {learning.status.final === "available" && (
                    <button
                      className="learning-button"
                      type="button"
                      disabled={busy}
                      onClick={() => startQuiz("final")}
                    >
                      Responder
                    </button>
                  )}
                </article>
              </section>

              {learning.status.content === "blocked" && (
                <p className="learning-locked" role="status">
                  O conteúdo está bloqueado. Responde primeiro ao questionário de diagnóstico.
                </p>
              )}

              {learning.levels.length > 0 && (
                <section className="learning-levels" aria-labelledby="levels-title">
                  <h2 id="levels-title">Níveis do recurso</h2>
                  {learning.levels.map((level) => (
                    <article className="learning-level" key={level.id}>
                      <div className="learning-level-heading">
                        <div>
                          <span className="eyebrow">Nível {level.level}</span>
                          <h3>{level.title}</h3>
                        </div>
                        <StatusBadge status={level.status} />
                      </div>
                      {level.status !== "blocked" && (
                        <>
                          {level.description && <p>{level.description}</p>}
                          <div className="learning-materials">
                            {level.video_url && (
                              <a href={level.video_url} target="_blank" rel="noreferrer">
                                Ver vídeo
                              </a>
                            )}
                            {level.pdf_url && (
                              <a href={level.pdf_url} target="_blank" rel="noreferrer">
                                Abrir PDF
                              </a>
                            )}
                          </div>
                        </>
                      )}
                      {level.status === "available" && (
                        <button
                          className="learning-button secondary"
                          type="button"
                          disabled={busy}
                          onClick={() => markLevelComplete(level.id)}
                        >
                          Marcar como concluído
                        </button>
                      )}
                    </article>
                  ))}
                </section>
              )}

              {quiz && (
                <section className="learning-quiz" aria-labelledby="quiz-title">
                  <div className="learning-level-heading">
                    <div>
                      <span className="eyebrow">{quiz.type}</span>
                      <h2 id="quiz-title">{quiz.name}</h2>
                    </div>
                    <button
                      className="learning-text-button"
                      type="button"
                      onClick={() => setQuiz(null)}
                    >
                      Fechar
                    </button>
                  </div>
                  <form onSubmit={handleQuizSubmit}>
                    {quiz.questions.map((question, index) => (
                      <fieldset className="learning-question" key={question.id}>
                        <legend>{index + 1}. {question.title}</legend>
                        {question.answers.map((answer) => (
                          <label className="learning-answer" key={answer.id}>
                            <input
                              type="radio"
                              name={`question-${question.id}`}
                              value={answer.id}
                              checked={Number(answers[question.id]) === answer.id}
                              onChange={() =>
                                setAnswers((current) => ({
                                  ...current,
                                  [question.id]: answer.id,
                                }))
                              }
                            />
                            {answer.answer}
                          </label>
                        ))}
                      </fieldset>
                    ))}
                    <button className="learning-button" type="submit" disabled={busy}>
                      {busy ? "A guardar…" : "Submeter respostas"}
                    </button>
                  </form>
                </section>
              )}

              {result && (
                <section className="learning-result" aria-live="polite">
                  <h2>Questionário concluído</h2>
                  <p>
                    Nota: <strong>{result.grade}%</strong>
                    {" · "}
                    {result.correct_answers} de {result.total_questions} respostas corretas
                  </p>
                </section>
              )}
              {quiz && (
                <p className="learning-hint">
                  As respostas são guardadas quando submetes o questionário.
                </p>
              )}
            </>
          )}
        </div>
      </main>
    </PublicLayout>
  );
}
