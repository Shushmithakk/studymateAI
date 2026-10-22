import React, { useState } from 'react';
import { api } from '../services/api';

export default function SummarizeView() {
  const [notes, setNotes] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const sampleLectureNotes = `Operating Systems — Process Synchronization & Deadlocks:
A process is a program in execution. When concurrent processes share resources like memory or files, race conditions can occur. To avoid race conditions, critical sections must satisfy mutual exclusion, progress, and bounded waiting.

Semaphores and mutexes are synchronization tools. A mutex provides binary locking, while a counting semaphore can control access to a finite set of resources.

Deadlock is a situation where a set of processes are blocked because each process holds a resource and waits for another resource held by another process.
The four necessary Coffman conditions for deadlock are:
1. Mutual Exclusion
2. Hold and Wait
3. No Preemption
4. Circular Wait

Deadlock handling methods include:
- Deadlock Prevention (invalidating at least one of the 4 conditions)
- Deadlock Avoidance (e.g., Dijkstra's Banker's Algorithm)
- Deadlock Detection and Recovery
- The Ostrich Algorithm (ignoring the problem, common in modern consumer OSes).`;

  const handleSummarize = async (e) => {
    e?.preventDefault();
    if (!notes.trim() || loading) return;

    if (notes.trim().length < 20) {
      setError('Please enter at least 20 characters of study notes to generate a summary.');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await api.summarizeNotes(notes.trim());
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to summarize notes.');
    } finally {
      setLoading(false);
    }
  };

  const handleInsertSample = () => {
    setNotes(sampleLectureNotes);
    setError(null);
  };

  return (
    <div style={{ maxWidth: '950px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.4rem' }}>
          <h3 style={{ fontSize: '1.2rem', color: '#1e293b' }}>
            📋 Summarize Study Notes
          </h3>
          <button
            type="button"
            className="btn-secondary"
            style={{ fontSize: '0.78rem', padding: '0.25rem 0.6rem' }}
            onClick={handleInsertSample}
          >
            📄 Insert Sample Lecture Notes
          </button>
        </div>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1.25rem' }}>
          Paste rough lecture notes, textbook chapters, or syllabus slides to get an executive summary, key terms glossary, and exam checklist.
        </p>

        <form onSubmit={handleSummarize}>
          <div className="form-group">
            <label className="form-label">
              Study Notes ({notes.length} characters)
            </label>
            <textarea
              className="form-textarea"
              rows={7}
              placeholder="Paste your study notes, paragraphs, or book excerpts here..."
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              disabled={loading}
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <button
              type="button"
              className="btn-secondary"
              onClick={() => { setNotes(''); setResult(null); setError(null); }}
              disabled={loading || !notes}
            >
              Clear Notes
            </button>

            <button type="submit" className="btn-primary" disabled={!notes.trim() || loading}>
              {loading ? (
                <>
                  <span className="typing-dots">
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                  </span>
                  <span>Generating Study Summary...</span>
                </>
              ) : (
                <>
                  <span>Summarize Notes</span>
                  <span>📋</span>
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
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '1px solid #e2e8f0', paddingBottom: '0.75rem' }}>
            <h2 style={{ fontSize: '1.25rem', fontWeight: 700, color: '#1e293b' }}>
              Study Summary & Key Insights
            </h2>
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

          {/* Section 1: Concise Summary */}
          <div className="explain-section">
            <span className="section-badge">📝 Concise Summary</span>
            <p style={{ fontSize: '0.95rem', lineHeight: '1.6', color: '#1e293b' }}>
              {result.concise_summary}
            </p>
          </div>

          {/* Section 2: Important Points & Quick Revision Grid */}
          <div className="summary-grid">
            <div className="explain-section">
              <span className="section-badge">🔑 Important Points</span>
              <ul style={{ paddingLeft: '1.25rem', fontSize: '0.9rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                {result.important_points?.map((pt, idx) => (
                  <li key={idx} style={{ color: '#334155' }}>{pt}</li>
                ))}
              </ul>
            </div>

            <div className="explain-section" style={{ backgroundColor: '#eff6ff', borderColor: '#bfdbfe' }}>
              <span className="section-badge" style={{ color: '#1d4ed8' }}>⚡ Quick Revision Checklist</span>
              <ul style={{ paddingLeft: '1.25rem', fontSize: '0.9rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
                {result.quick_revision_list?.map((rev, idx) => (
                  <li key={idx} style={{ color: '#1e3a8a' }}>{rev}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* Section 3: Key Terms & Definitions */}
          {result.key_terms && result.key_terms.length > 0 && (
            <div className="explain-section">
              <span className="section-badge">📚 Key Terms & Definitions</span>
              <div className="terms-grid">
                {result.key_terms.map((item, idx) => (
                  <div key={idx} className="term-card">
                    <div className="term-title">{item.term}</div>
                    <div style={{ color: '#475569', fontSize: '0.85rem' }}>{item.definition}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
