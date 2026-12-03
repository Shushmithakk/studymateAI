import React, { useEffect, useState } from 'react';
import { api } from '../services/api';
import MarkdownText from './MarkdownText';
import TimingBadge from './TimingBadge';

const STATUS = {
  accepted: { label: '✅ Accepted', color: '#059669' },
  wrong_answer: { label: '❌ Wrong answer', color: '#dc2626' },
  runtime_error: { label: '💥 Runtime error', color: '#dc2626' },
  compile_error: { label: '⚠️ Error in your code', color: '#d97706' },
  time_limit_exceeded: { label: '⏱ Time limit exceeded', color: '#d97706' },
};

export default function CodingView() {
  const [problems, setProblems] = useState([]);
  const [problem, setProblem] = useState(null);
  const [codeById, setCodeById] = useState({});
  const [result, setResult] = useState(null);
  const [hint, setHint] = useState(null);
  const [hintLevel, setHintLevel] = useState(0);
  const [running, setRunning] = useState(false);
  const [hintLoading, setHintLoading] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.getCodingProblems().then((d) => setProblems(d.problems)).catch((e) => setError(e.message));
  }, []);

  const open = async (id) => {
    setError(null);
    setResult(null);
    setHint(null);
    setHintLevel(0);
    try {
      const p = await api.getCodingProblem(id);
      setProblem(p);
      setCodeById((prev) => (prev[id] === undefined ? { ...prev, [id]: p.starter_code } : prev));
    } catch (e) {
      setError(e.message);
    }
  };

  const code = problem ? codeById[problem.id] ?? '' : '';
  const setCode = (value) => setCodeById((prev) => ({ ...prev, [problem.id]: value }));

  const run = async () => {
    if (!problem || running) return;
    setRunning(true);
    setError(null);
    try {
      setResult(await api.runCode(problem.id, code));
    } catch (e) {
      setError(e.message);
    } finally {
      setRunning(false);
    }
  };

  const nextHint = async () => {
    if (!problem || hintLoading) return;
    const level = Math.min(hintLevel + 1, 3);
    setHintLoading(true);
    try {
      setHint(await api.getHint(problem.id, level, code));
      setHintLevel(level);
    } catch (e) {
      setError(e.message);
    } finally {
      setHintLoading(false);
    }
  };

  const onKeyDown = (e) => {
    if (e.key === 'Tab') {
      e.preventDefault();
      const { selectionStart: s, selectionEnd: en } = e.target;
      const next = code.slice(0, s) + '    ' + code.slice(en);
      setCode(next);
      requestAnimationFrame(() => {
        e.target.selectionStart = e.target.selectionEnd = s + 4;
      });
    } else if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
      e.preventDefault();
      run();
    }
  };

  return (
    <div style={{ maxWidth: '1000px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>👨‍💻 Coding Practice</h3>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1rem' }}>
          Placement-style problems in Python. Your code is <strong>run against test cases</strong>, so a pass or fail is a fact, not an AI opinion.
          Write a function named <code>solve</code>.
        </p>
        <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
          {problems.map((p) => (
            <button
              key={p.id}
              className={`btn-secondary problem-chip ${problem?.id === p.id ? 'active' : ''}`}
              onClick={() => open(p.id)}
              title={p.topic}
            >
              <span className={`diff-dot ${p.difficulty}`} /> {p.title}
            </button>
          ))}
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

      {problem && (
        <div className="tool-card" style={{ marginTop: '1rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.5rem' }}>
            <h4 style={{ fontSize: '1.05rem', color: '#1e293b' }}>{problem.title}</h4>
            <span className="mode-badge demo">{problem.difficulty} · {problem.topic}</span>
          </div>
          <div style={{ margin: '0.75rem 0' }}><MarkdownText content={problem.statement} /></div>
          {problem.examples.map((ex, i) => (
            <div key={i} className="example-box">
              <div><strong>Example {i + 1}</strong></div>
              <div>Input: <code>{JSON.stringify(ex.input)}</code></div>
              <div>Output: <code>{JSON.stringify(ex.expected)}</code></div>
            </div>
          ))}

          <label className="form-label" style={{ marginTop: '1rem' }}>Your solution (Python) · Tab indents · Ctrl+Enter runs</label>
          <textarea
            className="code-editor"
            value={code}
            onChange={(e) => setCode(e.target.value)}
            onKeyDown={onKeyDown}
            spellCheck={false}
            rows={12}
          />

          <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.75rem', flexWrap: 'wrap', alignItems: 'center' }}>
            <button className="btn-primary" onClick={run} disabled={running}>
              {running ? 'Running...' : 'Run against tests ▶'}
            </button>
            <button className="btn-secondary" onClick={nextHint} disabled={hintLoading || hintLevel >= 3}>
              💡 {hintLevel === 0 ? 'Get a hint' : hintLevel >= 3 ? 'No more hints' : `Next hint (${hintLevel}/3)`}
            </button>
            <button className="btn-secondary" onClick={() => setCode(problem.starter_code)}>↺ Reset code</button>
            {result && <TimingBadge ms={result._elapsed_ms} label="Run" serverMs={result._server_ms} />}
          </div>

          {hint && (
            <div className="demo-banner" style={{ marginTop: '0.75rem' }}>
              <span>💡</span> <strong>Hint {hint.level}</strong> ({hint.source === 'ai' ? 'AI, based on your code' : 'curated'}): {hint.hint}
            </div>
          )}

          {result && (
            <div style={{ marginTop: '1rem' }}>
              <div style={{ fontWeight: 700, color: STATUS[result.status]?.color }}>
                {STATUS[result.status]?.label} · {result.passed}/{result.total} tests passed
                {result.runtime_ms !== undefined && <span style={{ fontWeight: 400, color: '#64748b' }}> · ran in {result.runtime_ms} ms</span>}
              </div>
              {result.error && <pre className="result-error">{result.error}</pre>}
              {result.results.map((r) => (
                <div key={r.test} className={`test-row ${r.passed ? 'pass' : 'fail'}`}>
                  <span>{r.passed ? '✅' : '❌'} Test {r.test}{r.visible ? '' : ' (hidden)'}</span>
                  {r.visible && (
                    <span className="test-detail">
                      input {r.input} · expected {r.expected}{r.output !== undefined && ` · got ${r.output}`}
                    </span>
                  )}
                  {r.error && <span className="test-detail">{r.error}</span>}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
