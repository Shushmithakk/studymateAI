import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import TimingBadge from './TimingBadge';

const CATEGORIES = [
  { id: 'quant', label: 'Quantitative' },
  { id: 'logical', label: 'Logical Reasoning' },
  { id: 'verbal', label: 'Verbal Ability' },
  { id: 'mixed', label: 'Mixed (like a real test)' },
];

function formatTime(seconds) {
  const m = Math.floor(seconds / 60);
  const s = seconds % 60;
  return `${m}:${String(s).padStart(2, '0')}`;
}

export default function AptitudeView() {
  const [category, setCategory] = useState('quant');
  const [count, setCount] = useState(10);
  const [data, setData] = useState(null);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [elapsed, setElapsed] = useState(0);
  const [finishedAt, setFinishedAt] = useState(null);

  const questions = data?.questions || [];
  const answeredCount = Object.keys(answers).length;
  const finished = questions.length > 0 && answeredCount === questions.length;

  // Running timer, stops when every question is answered
  useEffect(() => {
    if (!data || finished) return undefined;
    const started = Date.now() - elapsed * 1000;
    const id = setInterval(() => setElapsed(Math.floor((Date.now() - started) / 1000)), 1000);
    return () => clearInterval(id);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [data, finished]);

  useEffect(() => {
    if (finished && finishedAt === null) setFinishedAt(elapsed);
  }, [finished, finishedAt, elapsed]);

  const start = async (e) => {
    e?.preventDefault();
    if (loading) return;
    setLoading(true);
    setError(null);
    setData(null);
    setAnswers({});
    setElapsed(0);
    setFinishedAt(null);
    try {
      setData(await api.getAptitude(category, count));
    } catch (err) {
      setError(err.message || 'Could not load questions.');
    } finally {
      setLoading(false);
    }
  };

  const choose = (qIdx, optIdx) => {
    if (answers[qIdx] !== undefined) return;
    setAnswers((prev) => ({ ...prev, [qIdx]: optIdx }));
  };

  const correct = questions.filter((q, i) => answers[i] === q.correct_index).length;

  // Accuracy by topic, to show what to practise next
  const byTopic = {};
  questions.forEach((q, i) => {
    if (answers[i] === undefined) return;
    byTopic[q.topic] = byTopic[q.topic] || { right: 0, total: 0 };
    byTopic[q.topic].total += 1;
    if (answers[i] === q.correct_index) byTopic[q.topic].right += 1;
  });
  const topicRows = Object.entries(byTopic).sort((a, b) => a[1].right / a[1].total - b[1].right / b[1].total);

  return (
    <div style={{ maxWidth: '900px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>🧮 Aptitude Practice</h3>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1.25rem' }}>
          Placement-style quantitative, logical and verbal questions. Quant and logical answers are{' '}
          <strong>calculated by code, not written by an AI</strong>, so they are always correct and load instantly.
        </p>
        <form onSubmit={start}>
          <div style={{ display: 'grid', gridTemplateColumns: '3fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div>
              <label className="form-label">Section</label>
              <select className="form-select" value={category} onChange={(e) => setCategory(e.target.value)} disabled={loading}>
                {CATEGORIES.map((c) => (
                  <option key={c.id} value={c.id}>{c.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="form-label">Questions</label>
              <select className="form-select" value={count} onChange={(e) => setCount(Number(e.target.value))} disabled={loading}>
                {[5, 10, 15, 20].map((n) => (
                  <option key={n} value={n}>{n} Questions</option>
                ))}
              </select>
            </div>
          </div>
          <button type="submit" className="btn-primary" disabled={loading}>
            {data ? 'New Set' : 'Start Practice'} <span>🧮</span>
          </button>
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

      {data && (
        <div>
          <div className="quiz-score-header">
            <div>
              <span style={{ fontSize: '0.82rem', color: '#1e40af', fontWeight: 600, textTransform: 'uppercase' }}>
                {CATEGORIES.find((c) => c.id === data.category)?.label}
              </span>
              <div style={{ fontSize: '1.15rem', fontWeight: 700, color: '#1e3a8a' }}>
                Score: {correct} / {questions.length} · Answered {answeredCount}/{questions.length}
              </div>
            </div>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
              <span className="timing-badge fast">⏳ {formatTime(finished && finishedAt !== null ? finishedAt : elapsed)}</span>
              <TimingBadge ms={data._elapsed_ms} label="Generated in" serverMs={data._server_ms} />
            </div>
          </div>

          {questions.map((q, qIdx) => {
            const answered = answers[qIdx] !== undefined;
            const isCorrect = answers[qIdx] === q.correct_index;
            return (
              <div key={q.id} className="quiz-question-card">
                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <span style={{ fontSize: '0.82rem', fontWeight: 700, color: '#2563eb' }}>
                    Q{qIdx + 1} · {q.topic} · {q.difficulty}
                  </span>
                  {answered && (
                    <span style={{ fontSize: '0.82rem', fontWeight: 600, color: isCorrect ? '#059669' : '#dc2626' }}>
                      {isCorrect ? '✅ Correct' : '❌ Incorrect'}
                    </span>
                  )}
                </div>
                <h4 style={{ fontSize: '1rem', fontWeight: 600, color: '#1e293b', marginBottom: '0.75rem' }}>{q.question}</h4>
                <div className="options-list">
                  {q.options.map((option, optIdx) => {
                    let cls = 'quiz-option-btn';
                    if (answered) {
                      if (optIdx === q.correct_index) cls += ' correct';
                      else if (optIdx === answers[qIdx]) cls += ' wrong';
                    }
                    return (
                      <button key={optIdx} className={cls} onClick={() => choose(qIdx, optIdx)} disabled={answered}>
                        <span className="option-letter">{['A', 'B', 'C', 'D'][optIdx]}</span>
                        <span>{option}</span>
                      </button>
                    );
                  })}
                </div>
                {answered && (
                  <div className="explanation-box">
                    <strong>Solution: </strong>
                    <span>{q.explanation}</span>
                  </div>
                )}
              </div>
            );
          })}

          {finished && (
            <div className="tool-card" style={{ marginTop: '1rem' }}>
              <h3 style={{ fontSize: '1.1rem', color: '#1e293b', marginBottom: '0.5rem' }}>
                🏁 Result: {correct}/{questions.length} ({Math.round((correct / questions.length) * 100)}%) in {formatTime(finishedAt ?? elapsed)}
              </h3>
              <p style={{ fontSize: '0.85rem', color: '#64748b', marginBottom: '0.75rem' }}>
                About {Math.round((finishedAt ?? elapsed) / questions.length)} seconds per question. Real placement tests usually allow 45 to 90 seconds.
              </p>
              <div className="topic-table">
                {topicRows.map(([topic, v]) => (
                  <div key={topic} className="topic-row">
                    <span>{topic}</span>
                    <div className="topic-bar"><div style={{ width: `${(v.right / v.total) * 100}%` }} /></div>
                    <span>{v.right}/{v.total}</span>
                  </div>
                ))}
              </div>
              <button className="btn-primary" style={{ marginTop: '1rem' }} onClick={start}>Practise again 🔁</button>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
