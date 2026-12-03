import React from 'react';

export default function Sidebar({ activeTab, setActiveTab, health, mobileOpen, setMobileOpen, onOpenKeyModal }) {
  const navItems = [
    { section: 'Study' },
    { id: 'chat', label: 'AI Chat Assistant', icon: '💬' },
    { id: 'explain', label: 'Explain Concept', icon: '💡' },
    { id: 'summarize', label: 'Summarize Notes', icon: '📋' },
    { id: 'quiz', label: 'Practice Quiz', icon: '📝' },
    { id: 'flashcards', label: 'Study Flashcards', icon: '🗂️' },
    { section: 'Placement Prep' },
    { id: 'aptitude', label: 'Aptitude Practice', icon: '🧮' },
    { id: 'coding', label: 'Coding Practice', icon: '👨‍💻' },
    { id: 'interview', label: 'Mock Interview', icon: '🎤' },
    { id: 'project', label: 'Project & Resume', icon: '📁' },
  ];

  const handleSelectTab = (tabId) => {
    setActiveTab(tabId);
    if (setMobileOpen) setMobileOpen(false);
  };

  return (
    <aside className={`sidebar ${mobileOpen ? 'mobile-open' : ''}`}>
      <div className="sidebar-header">
        <div className="brand">
          <div className="brand-icon">🎓</div>
          <div>
            <h1 className="brand-name">StudyMate AI</h1>
            <span className="brand-tag">Intelligent Study Assistant</span>
          </div>
        </div>
      </div>

      <nav className="nav-links">
        {navItems.map((item) => item.section ? (
          <div key={item.section} className="nav-section-label">{item.section}</div>
        ) : (
          <button
            key={item.id}
            className={`nav-item-btn ${activeTab === item.id ? 'active' : ''}`}
            onClick={() => handleSelectTab(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="system-status">
          <div className={`status-indicator ${health.status === 'healthy' ? 'healthy' : ''}`} />
          <span style={{ color: '#cbd5e1' }}>
            {health.status === 'healthy' ? 'Backend Connected' : 'Connecting...'}
          </span>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span style={{ color: '#94a3b8', fontSize: '0.72rem' }}>AI Engine:</span>
          <button
            onClick={onOpenKeyModal}
            className={`mode-badge ${health.ai_mode === 'live' ? 'live' : 'demo'}`}
            style={{ border: 'none', cursor: 'pointer' }}
            title="Click to configure Gemini API Key"
          >
            {health.ai_mode === 'live' ? '⚡ Gemini Live' : '💡 Demo (Click to connect)'}
          </button>
        </div>
      </div>
    </aside>
  );
}
