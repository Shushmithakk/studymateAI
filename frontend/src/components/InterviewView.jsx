import React, { useState } from 'react';
import { api } from '../services/api';
import TimingBadge from './TimingBadge';

function scoreColor(score) {
  if (score >= 8) return '#059669';
  if (score >= 5) return '#d97706';
  return '#dc2626';
}

export default function InterviewView() {
  const [category, setCategory] = useState('mixed');
  const [question, setQuestion] = useState(null);
  const [asked, setAsked] = useState([]);
  const [answer, setAnswer] = useState('');
  const [result, setResult] = useState(null);
  const [scores, setScores] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const nextQuestion = async () => {
    setError(null);
    setResult(null);
    setAnswer('');
    try {
      const q = await api.getInterviewQuestion(category, asked);
      setQuestion(q);
      setAsked((prev) => [...prev, q.question]);
    } catch (e) {
      setError(e.message);
    }
  };

  const submit = async () => {
    if (!question || loading) return;
    setLoading(true);
    setError(null);
    try {
      const r = await api.evaluateAnswer(question.question, answer, question.category);
      setResult(r);
      setScores((prev) => [...prev, r.score]);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const average = scores.length ? (scores.reduce((a, b) => a + b, 0) / scores.length).toFixed(1) : null;

  return (
    <div style={{ maxWidth: '900px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>🎤 Mock Interview</h3>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1rem' }}>
          Answer a technical or HR question in your own words and get scored feedback. Each question has a fixed checklist of
          key points, and the feedback is judged against it.
        </p>
        <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center', flexWrap: 'wrap' }}>
          <select className="form-select" style={{ maxWidth: '220px' }} value={category} onChange={(e) => setCategory(e.target.value)}>
            <option value="mixed">Mixed</option>
            <option value="technical">Technical (CS fundamentals)</option>
            <option value="hr">HR / Behavioural</option>
          </select>
          <button className="btn-primary" onClick={nextQuestion}>{question ? 'Next question' : 'Start interview'} 🎤</button>
          {average && <span className="timing-badge fast">Session average: {average}/10 · {scores.length} answered</span>}
        </div>
      </div>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button className="btn-secondary" style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }} onClick={() => setError(null)}>
            Dismiss
          </button>
        </div>
      )}

      {question && (
        <div className="tool-card" style={{ marginTop: '1rem' }}>
          <span className="mode-badge demo">{question.category === 'hr' ? 'HR' : 'Technical'}</span>
          <h4 style={{ fontSize: '1.1rem', color: '#1e293b', margin: '0.6rem 0' }}>{question.question}</h4>
          <textarea
            className="form-input"
            rows={7}
            placeholder="Type your answer as you would say it in an interview..."
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            disabled={loading || !!result}
          />
          <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem', alignItems: 'center', flexWrap: 'wrap' }}>
            <button className="btn-primary" onClick={submit} disabled={loading || !!result || answer.trim().length < 10}>
              {loading ? 'Evaluating...' : 'Get feedback'}
            </button>
            {result && <TimingBadge ms={result._elapsed_ms} label="Feedback in" serverMs={result._server_ms} />}
          </div>

          {result && (
            <div style={{ marginTop: '1rem' }}>
              {result.is_demo && result.demo_disclaimer && (
                <div className="demo-banner"><span>ℹ️</span> {result.demo_disclaimer}</div>
              )}
              <div style={{ fontSize: '1.6rem', fontWeight: 800, color: scoreColor(result.score) }}>{result.score}/10</div>
              <p style={{ color: '#334155', margin: '0.25rem 0 0.75rem' }}>{result.verdict}</p>
              {result.strengths.length > 0 && (
                <div className="feedback-block good">
                  <strong>What worked</strong>
                  <ul>{result.strengths.map((s, i) => <li key={i}>{s}</li>)}</ul>
                </div>
              )}
              {result.improvements.length > 0 && (
                <div className="feedback-block improve">
                  <strong>How to improve</strong>
                  <ul>{result.improvements.map((s, i) => <li key={i}>{s}</li>)}</ul>
                </div>
              )}
              {result.model_answer && (
                <div className="explanation-box"><strong>A strong answer: </strong>{result.model_answer}</div>
              )}
              <details style={{ marginTop: '0.75rem' }}>
                <summary style={{ cursor: 'pointer', color: '#2563eb' }}>Key points a strong answer covers</summary>
                <ul>{question.look_for.map((p, i) => <li key={i}>{p}</li>)}</ul>
              </details>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
