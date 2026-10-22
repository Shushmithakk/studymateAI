import React, { useState } from 'react';
import { api } from '../services/api';
import MarkdownText from './MarkdownText';

export default function ExplainView() {
  const [topic, setTopic] = useState('');
  const [level, setLevel] = useState('beginner');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleExplain = async (e) => {
    e?.preventDefault();
    if (!topic.trim() || loading) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await api.explainConcept(topic.trim(), level);
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to generate explanation. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const sampleTopics = ['Dijkstra\'s Algorithm', 'Virtual Memory & Paging', 'TCP 3-Way Handshake', 'Polymorphism in OOP'];

  return (
    <div style={{ maxWidth: '900px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>
          💡 Explain a Concept
        </h3>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1.25rem' }}>
          Break down any complex computer science or academic topic into crystal-clear definitions, steps, and real-world analogies.
        </p>

        <form onSubmit={handleExplain}>
          <div style={{ display: 'grid', gridTemplateColumns: '2fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div>
              <label className="form-label">Concept or Topic</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g., Recursion, B-Trees, Normalization..."
                value={topic}
                onChange={(e) => setTopic(e.target.value)}
                disabled={loading}
              />
            </div>
            <div>
              <label className="form-label">Depth / Level</label>
              <select
                className="form-select"
                value={level}
                onChange={(e) => setLevel(e.target.value)}
                disabled={loading}
              >
                <option value="beginner">🌱 Beginner (Intuitive)</option>
                <option value="intermediate">🎓 Intermediate (Undergrad)</option>
                <option value="advanced">🔬 Advanced (In-Depth)</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
              <span style={{ fontSize: '0.78rem', color: '#64748b' }}>Quick picks:</span>
              {sampleTopics.map((t) => (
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
                  <span>Generating Explanation...</span>
                </>
              ) : (
                <>
                  <span>Explain Concept</span>
                  <span>💡</span>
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

      {result && (
        <div className="tool-card explain-result-card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', borderBottom: '1px solid #e2e8f0', paddingBottom: '0.75rem' }}>
            <div>
              <h2 style={{ fontSize: '1.35rem', fontWeight: 700, color: '#1e293b' }}>
                {result.topic}
              </h2>
              <span style={{ fontSize: '0.8rem', color: '#64748b', textTransform: 'capitalize' }}>
                Difficulty: <strong>{result.level}</strong>
              </span>
            </div>
            {result.is_demo && (
              <span className="mode-badge demo" title="Simulated demo output">
                💡 Demo Mode
              </span>
            )}
          </div>

          {result.is_demo && result.demo_disclaimer && (
            <div className="demo-banner">
              <span>ℹ️</span> {result.demo_disclaimer}
            </div>
          )}

          {/* Section 1: Definition */}
          <div className="explain-section">
            <span className="section-badge">1. Core Definition</span>
            <p style={{ fontSize: '0.95rem', lineHeight: '1.6', color: '#1e293b' }}>
              {result.definition}
            </p>
          </div>

          {/* Section 2: Step-by-Step Breakdown */}
          <div className="explain-section">
            <span className="section-badge">2. Step-by-Step Breakdown</span>
            <div className="step-list">
              {result.step_by_step && result.step_by_step.map((step, idx) => (
                <div key={idx} className="step-item">
                  <span style={{ color: '#2563eb', fontWeight: 700 }}>•</span>
                  <span>{step}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Section 3: Practical Example */}
          <div className="explain-section">
            <span className="section-badge">3. Practical Example & Real-World Analogy</span>
            <div style={{ fontSize: '0.92rem', lineHeight: '1.6', color: '#334155' }}>
              <MarkdownText content={result.practical_example} />
            </div>
          </div>

          {/* Section 4: Recap */}
          <div className="explain-section" style={{ backgroundColor: '#eff6ff', borderColor: '#bfdbfe' }}>
            <span className="section-badge" style={{ color: '#1d4ed8' }}>4. Quick Recap</span>
            <p style={{ fontSize: '0.92rem', fontWeight: 500, color: '#1e3a8a' }}>
              {result.recap}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
