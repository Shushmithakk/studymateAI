import React from 'react';

export default function SuggestedPrompts({ onSelectPrompt }) {
  const prompts = [
    { title: 'Explain recursion with a simple example', tag: 'Data Structures' },
    { title: 'Summarize operating system process vs thread', tag: 'Operating Systems' },
    { title: 'Generate a quiz on computer networks and OSI model', tag: 'Networking' },
    { title: 'Explain database normalization (1NF to 3NF)', tag: 'Databases' },
  ];

  return (
    <div className="suggested-prompts-container">
      <div className="suggested-prompts-title">Suggested Study Topics</div>
      <div className="suggested-prompts-grid">
        {prompts.map((p, idx) => (
          <button
            key={idx}
            className="prompt-card"
            onClick={() => onSelectPrompt(p.title)}
          >
            <span>💡</span>
            <div>
              <div style={{ fontWeight: 500 }}>{p.title}</div>
              <span style={{ fontSize: '0.72rem', color: '#64748b' }}>{p.tag}</span>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}
