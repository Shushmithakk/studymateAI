import React, { useState } from 'react';
import { api } from '../services/api';
import TimingBadge from './TimingBadge';

export default function ProjectResumeView() {
  const [tab, setTab] = useState('project');
  const [title, setTitle] = useState('');
  const [tech, setTech] = useState('');
  const [description, setDescription] = useState('');
  const [bullets, setBullets] = useState('');
  const [role, setRole] = useState('');
  const [projectResult, setProjectResult] = useState(null);
  const [resumeResult, setResumeResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const run = async (fn, setter) => {
    if (loading) return;
    setLoading(true);
    setError(null);
    try {
      setter(await fn());
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const copy = (text) => navigator.clipboard?.writeText(text).catch(() => {});

  return (
    <div style={{ maxWidth: '900px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>📁 Project and Resume Helper</h3>
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
          <button className={`btn-secondary problem-chip ${tab === 'project' ? 'active' : ''}`} onClick={() => setTab('project')}>
            Project interview questions
          </button>
          <button className={`btn-secondary problem-chip ${tab === 'resume' ? 'active' : ''}`} onClick={() => setTab('resume')}>
            Resume bullet review
          </button>
        </div>

        {tab === 'project' ? (
          <form onSubmit={(e) => { e.preventDefault(); run(() => api.projectQuestions(title, description, tech), setProjectResult); }}>
            <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1rem' }}>
              Interviewers spend most of their time on your projects. Describe yours and practise the questions they are likely to ask.
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
              <div>
                <label className="form-label">Project title</label>
                <input className="form-input" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g., StudyMate AI" />
              </div>
              <div>
                <label className="form-label">Technologies</label>
                <input className="form-input" value={tech} onChange={(e) => setTech(e.target.value)} placeholder="e.g., React, Flask, Gemini API" />
              </div>
            </div>
            <label className="form-label">What does it do and what did you build?</label>
            <textarea className="form-input" rows={5} value={description} onChange={(e) => setDescription(e.target.value)}
              placeholder="Problem it solves, main features, how it works, what part you built..." />
            <button type="submit" className="btn-primary" style={{ marginTop: '0.75rem' }}
              disabled={loading || !title.trim() || description.trim().length < 20}>
              {loading ? 'Generating...' : 'Generate interview questions'}
            </button>
          </form>
        ) : (
          <form onSubmit={(e) => { e.preventDefault(); run(() => api.reviewResume(bullets, role), setResumeResult); }}>
            <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1rem' }}>
              Paste your resume bullets, one per line. Rule-based checks flag weak verbs, missing numbers and length.
              With an API key, the AI also rewrites each bullet without inventing facts.
            </p>
            <label className="form-label">Target role (optional)</label>
            <input className="form-input" value={role} onChange={(e) => setRole(e.target.value)} placeholder="e.g., Software Engineer" style={{ marginBottom: '1rem' }} />
            <label className="form-label">Bullets (one per line, up to 12)</label>
            <textarea className="form-input" rows={7} value={bullets} onChange={(e) => setBullets(e.target.value)}
              placeholder={'Worked on a chatbot project\nBuilt a Flask REST API using Python that reduced report time by 40%'} />
            <button type="submit" className="btn-primary" style={{ marginTop: '0.75rem' }} disabled={loading || bullets.trim().length < 10}>
              {loading ? 'Reviewing...' : 'Review bullets'}
            </button>
          </form>
        )}
      </div>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button className="btn-secondary" style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }} onClick={() => setError(null)}>
            Dismiss
          </button>
        </div>
      )}

      {tab === 'project' && projectResult && (
        <div style={{ marginTop: '1rem' }}>
          <TimingBadge ms={projectResult._elapsed_ms} label="Generated in" serverMs={projectResult._server_ms} />
          {projectResult.is_demo && projectResult.demo_disclaimer && (
            <div className="demo-banner"><span>ℹ️</span> {projectResult.demo_disclaimer}</div>
          )}
          {projectResult.questions.map((q, i) => (
            <div key={i} className="quiz-question-card">
              <h4 style={{ fontSize: '1rem', color: '#1e293b' }}>{i + 1}. {q.question}</h4>
              <details style={{ marginTop: '0.5rem' }}>
                <summary style={{ cursor: 'pointer', color: '#2563eb' }}>Why they ask it and how to answer</summary>
                {q.why_asked && <p style={{ margin: '0.5rem 0' }}><strong>Why: </strong>{q.why_asked}</p>}
                {q.answer_tips && <p><strong>Tip: </strong>{q.answer_tips}</p>}
              </details>
            </div>
          ))}
        </div>
      )}

      {tab === 'resume' && resumeResult && (
        <div style={{ marginTop: '1rem' }}>
          <TimingBadge ms={resumeResult._elapsed_ms} label="Reviewed in" serverMs={resumeResult._server_ms} />
          {resumeResult.is_demo && resumeResult.demo_disclaimer && (
            <div className="demo-banner"><span>ℹ️</span> {resumeResult.demo_disclaimer}</div>
          )}
          {resumeResult.bullets.map((b, i) => (
            <div key={i} className="quiz-question-card">
              <div style={{ color: '#334155' }}><strong>Original:</strong> {b.original}</div>
              {b.issues.length === 0 && <div style={{ color: '#059669', marginTop: '0.4rem' }}>✅ Passes the basic checks</div>}
              {b.issues.length > 0 && (
                <ul className="issue-list">{b.issues.map((x, j) => <li key={j}>⚠️ {x}</li>)}</ul>
              )}
              {b.improved && (
                <div className="explanation-box">
                  <strong>Suggested: </strong>{b.improved}
                  {b.reason && <div style={{ color: '#64748b', marginTop: '0.25rem' }}>{b.reason}</div>}
                  <button className="btn-secondary" style={{ marginTop: '0.4rem', padding: '0.2rem 0.5rem', fontSize: '0.75rem' }} onClick={() => copy(b.improved)}>Copy</button>
                  <div style={{ color: '#b45309', fontSize: '0.78rem', marginTop: '0.3rem' }}>Replace any [placeholders] with your real numbers before using it.</div>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
