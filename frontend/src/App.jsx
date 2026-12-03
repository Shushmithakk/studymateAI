import React, { useState, useEffect } from 'react';
import Sidebar from './components/Sidebar';
import ChatView from './components/ChatView';
import ExplainView from './components/ExplainView';
import SummarizeView from './components/SummarizeView';
import QuizView from './components/QuizView';
import FlashcardsView from './components/FlashcardsView';
import AptitudeView from './components/AptitudeView';
import CodingView from './components/CodingView';
import InterviewView from './components/InterviewView';
import ProjectResumeView from './components/ProjectResumeView';
import ApiKeyModal from './components/ApiKeyModal';
import { api } from './services/api';

export default function App() {
  const [activeTab, setActiveTab] = useState('chat');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [isKeyModalOpen, setIsKeyModalOpen] = useState(false);
  const [health, setHealth] = useState({
    status: 'checking',
    ai_mode: 'demo',
  });
  const [serverError, setServerError] = useState(null);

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

  useEffect(() => {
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
    aptitude: {
      title: 'Aptitude Practice',
      subtitle: 'Quantitative, logical and verbal questions with computed, always-correct answers',
    },
    coding: {
      title: 'Coding Practice',
      subtitle: 'Solve placement-style problems; your code is run against real test cases',
    },
    interview: {
      title: 'Mock Interview',
      subtitle: 'Practise technical and HR answers and get scored feedback',
    },
    project: {
      title: 'Project & Resume Helper',
      subtitle: 'Prepare for questions about your projects and sharpen your resume bullets',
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
        onOpenKeyModal={() => setIsKeyModalOpen(true)}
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

            <button
              className="btn-secondary"
              onClick={() => setIsKeyModalOpen(true)}
              style={{
                fontSize: '0.8rem',
                padding: '0.35rem 0.75rem',
                borderColor: health.ai_mode === 'live' ? '#86efac' : '#fde68a',
                backgroundColor: health.ai_mode === 'live' ? '#f0fdf4' : '#fffbeb',
                color: health.ai_mode === 'live' ? '#15803d' : '#b45309',
                fontWeight: 600
              }}
            >
              🔑 {health.ai_mode === 'live' ? 'Manage API Key' : 'Connect API Key'}
            </button>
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
          {activeTab === 'aptitude' && <AptitudeView />}
          {activeTab === 'coding' && <CodingView />}
          {activeTab === 'interview' && <InterviewView />}
          {activeTab === 'project' && <ProjectResumeView />}
        </div>
      </main>

      {/* Gemini API Key Configuration Modal */}
      <ApiKeyModal
        isOpen={isKeyModalOpen}
        onClose={() => setIsKeyModalOpen(false)}
        onKeyActivated={checkServerHealth}
        currentMode={health.ai_mode}
      />
    </div>
  );
}
