import React, { useState } from 'react';
import { api } from '../services/api';

export default function QuizView() {
  const [topic, setTopic] = useState('');
  const [count, setCount] = useState(4);
  const [quizData, setQuizData] = useState(null);
  const [userAnswers, setUserAnswers] = useState({}); // { [questionIndex]: selectedOptionIndex }
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerateQuiz = async (e) => {
    e?.preventDefault();
    if (!topic.trim() || loading) return;

    setLoading(true);
    setError(null);
    setQuizData(null);
    setUserAnswers({});

    try {
      const data = await api.generateQuiz(topic.trim(), count);
      setQuizData(data);
    } catch (err) {
      setError(err.message || 'Failed to generate practice quiz.');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectOption = (questionIdx, optionIdx) => {
    // If student has already answered this question, don't allow changing
    if (userAnswers[questionIdx] !== undefined) return;

    setUserAnswers((prev) => ({
      ...prev,
      [questionIdx]: optionIdx,
    }));
  };

  const handleResetQuiz = () => {
    setUserAnswers({});
  };

  // Calculate score
  const totalQuestions = quizData?.questions?.length || 0;
  const answeredCount = Object.keys(userAnswers).length;
  let correctCount = 0;

  if (quizData?.questions) {
    quizData.questions.forEach((q, idx) => {
      if (userAnswers[idx] === q.correct_index) {
        correctCount += 1;
      }
    });
  }

  const sampleQuizTopics = ['Computer Networks & TCP/IP', 'Data Structures & Trees', 'SQL & DBMS', 'Software Engineering'];

  return (
    <div style={{ maxWidth: '900px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>
          📝 Practice Quiz Generator
        </h3>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1.25rem' }}>
          Test your conceptual mastery with interactive multiple-choice questions. Answers and explanations are revealed as you answer!
        </p>

        <form onSubmit={handleGenerateQuiz}>
          <div style={{ display: 'grid', gridTemplateColumns: '3fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div>
              <label className="form-label">Subject or Quiz Topic</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g., Operating Systems, Graph Algorithms, OOP concepts..."
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                disabled={loading}
              />
            </div>

            <div>
              <label className="form-label">Questions</label>
              <select
                className="form-select"
                value={count}
                onChange={(e) => setCount(Number(e.target.value))}
                disabled={loading}
              >
                <option value={3}>3 Questions</option>
                <option value={4}>4 Questions</option>
                <option value={5}>5 Questions</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
              <span style={{ fontSize: '0.78rem', color: '#64748b' }}>Quick picks:</span>
              {sampleQuizTopics.map((t) => (
                <button
                  type="button"
                  key={t}
                  className="btn-secondary"
                  style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }}
                  onClick={() => setTopic(t)}
                >
                  {t}
                </button>
              ))}
            </div>

            <button type="submit" className="btn-primary" disabled={!topic.trim() || loading}>
              {loading ? (
                <>
                  <span className="typing-dots">
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                  </span>
                  <span>Generating Quiz...</span>
                </>
              ) : (
                <>
                  <span>Generate Quiz</span>
                  <span>📝</span>
                </>
              )}
            </button>
          </div>
        </form>
      </div>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button className="btn-secondary" style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }} onClick={() => setError(null)}>
            Dismiss
          </button>
        </div>
      )}

      {quizData && (
        <div>
          {/* Score Header */}
          <div className="quiz-score-header">
            <div>
              <span style={{ fontSize: '0.82rem', color: '#1e40af', fontWeight: 600, textTransform: 'uppercase' }}>
                Topic: {quizData.topic}
              </span>
              <div style={{ fontSize: '1.15rem', fontWeight: 700, color: '#1e3a8a' }}>
                Score: {correctCount} / {totalQuestions} {answeredCount > 0 && `(${Math.round((correctCount / totalQuestions) * 100)}%)`}
              </div>
            </div>

            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
              {quizData.is_demo && (
                <span className="mode-badge demo" title="Simulated demo output">
                  💡 Demo Mode
                </span>
              )}
              {answeredCount > 0 && (
                <button className="btn-secondary" onClick={handleResetQuiz} style={{ fontSize: '0.8rem' }}>
                  🔄 Retake
                </button>
              )}
            </div>
          </div>

          {quizData.is_demo && quizData.demo_disclaimer && (
            <div className="demo-banner">
              <span>ℹ️</span> {quizData.demo_disclaimer}
            </div>
          )}

          {/* Questions */}
          {quizData.questions?.map((q, qIdx) => {
            const hasAnswered = userAnswers[qIdx] !== undefined;
            const selectedOpt = userAnswers[qIdx];
            const isCorrect = selectedOpt === q.correct_index;

            return (
              <div key={q.id || qIdx} className="quiz-question-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.82rem', fontWeight: 700, color: '#2563eb' }}>
                    Question {qIdx + 1} of {totalQuestions}
                  </span>
                  {hasAnswered && (
                    <span style={{ fontSize: '0.82rem', fontWeight: 600, color: isCorrect ? '#059669' : '#dc2626' }}>
                      {isCorrect ? '✅ Correct' : '❌ Incorrect'}
                    </span>
                  )}
                </div>

                <h4 style={{ fontSize: '1rem', fontWeight: 600, color: '#1e293b', marginBottom: '0.75rem' }}>
                  {q.question}
                </h4>

                <div className="options-list">
                  {q.options?.map((option, optIdx) => {
                    let optionClass = 'quiz-option-btn';

                    if (hasAnswered) {
                      if (optIdx === q.correct_index) {
                        optionClass += ' correct';
                      } else if (optIdx === selectedOpt) {
                        optionClass += ' wrong';
                      }
                    } else if (selectedOpt === optIdx) {
                      optionClass += ' selected';
                    }

                    const optionLetters = ['A', 'B', 'C', 'D'];

                    return (
                      <button
                        key={optIdx}
                        className={optionClass}
                        onClick={() => handleSelectOption(qIdx, optIdx)}
                        disabled={hasAnswered}
                      >
                        <span style={{
                          fontWeight: 700,
                          width: '24px',
                          height: '24px',
                          display: 'inline-flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          backgroundColor: 'rgba(0,0,0,0.06)',
                          borderRadius: '4px',
                          fontSize: '0.78rem'
                        }}>
                          {optionLetters[optIdx] || optIdx + 1}
                        </span>
                        <span>{option}</span>
                      </button>
                    );
                  })}
                </div>

                {hasAnswered && (
                  <div className="explanation-box">
                    <strong>Explanation: </strong>
                    <span>{q.explanation}</span>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
