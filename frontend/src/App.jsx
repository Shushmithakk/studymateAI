import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatView from './components/ChatView';
import ExplainView from './components/ExplainView';
import SummarizeView from './components/SummarizeView';
import QuizView from './components/QuizView';
import FlashcardsView from './components/FlashcardsView';
import { api } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('chat');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [health, setHealth] = useState({
    status: 'checking',
    ai_mode: 'demo',
  });
  const [serverError, setServerError] = useState(null);

  useEffect(() => {
    // Check backend health on initial load
    const checkServerHealth = async () => {
      try {
        const res = await api.getHealth();
        setHealth(res);
        setServerError(null);
      } catch (err) {
        setHealth({ status: 'offline', ai_mode: 'demo' });
        setServerError(
          'Backend is currently offline. Start the Flask server in backend/ folder to connect.'
        );
      }
    };

    checkServerHealth();
    // Periodic check every 15 seconds
    const interval = setInterval(checkServerHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const viewTitles = {
    chat: {
      title: 'Interactive Study Chatbot',
      subtitle: 'Ask academic questions, debug code, and explore complex topics',
    },
    explain: {
      title: 'Concept Explainer',
      subtitle: 'Understand complex concepts step-by-step with real-world analogies',
    },
    summarize: {
      title: 'Study Notes Summarizer',
      subtitle: 'Extract executive summaries, key terms glossary, and exam checklist',
    },
    quiz: {
      title: 'Practice Quiz Generator',
      subtitle: 'Test your understanding with instant feedback multiple-choice questions',
    },
    flashcards: {
      title: 'Interactive Study Flashcards',
      subtitle: 'Active recall flashcards for fast exam and interview preparation',
    },
  };

  return (
    <div className="app-container">
      {/* Left Sidebar */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        health={health}
        mobileOpen={mobileOpen}
        setMobileOpen={setMobileOpen}
      />

      {/* Main Content Area */}
      <main className="main-wrapper">
        {/* Top Header */}
        <header className="top-header">
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <button
              className="mobile-toggle-btn"
              onClick={() => setMobileOpen(!mobileOpen)}
              title="Toggle Menu"
            >
              ☰
            </button>
            <div className="header-title-box">
              <h2>{viewTitles[activeTab]?.title}</h2>
              <p>{viewTitles[activeTab]?.subtitle}</p>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            {health.ai_mode === 'live' ? (
              <span className="mode-badge live" title="Connected to Google Gemini AI">
                ⚡ Gemini LLM Active
              </span>
            ) : (
              <span className="mode-badge demo" title="Running in built-in offline educational demo mode">
                💡 Offline Demo Mode
              </span>
            )}
          </div>
        </header>

        {/* View Content */}
        <div className="view-content-area">
          {serverError && (
            <div className="error-banner">
              <span>⚠️ {serverError}</span>
              <button
                className="btn-secondary"
                style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }}
                onClick={() => setServerError(null)}
              >
                Dismiss
              </button>
            </div>
          )}

          {activeTab === 'chat' && <ChatView health={health} />}
          {activeTab === 'explain' && <ExplainView />}
          {activeTab === 'summarize' && <SummarizeView />}
          {activeTab === 'quiz' && <QuizView />}
          {activeTab === 'flashcards' && <FlashcardsView />}
        </div>
      </main>
    </div>
  );
}
