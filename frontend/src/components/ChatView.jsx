import React, { useState, useRef, useEffect } from 'react';
import { api } from '../services/api';
import MarkdownText from './MarkdownText';
import SuggestedPrompts from './SuggestedPrompts';

export default function ChatView({ health }) {
  const [messages, setMessages] = useState([
    {
      sender: 'assistant',
      text: "Hello! I'm your StudyMate AI Tutor 🎓. What concept, subject, or problem would you like to explore today?",
      is_demo: false,
    },
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSend = async (messageText = null) => {
    const textToSend = typeof messageText === 'string' ? messageText : input;
    if (!textToSend.trim() || loading) return;

    const userMessage = { sender: 'user', text: textToSend.trim() };
    const newHistory = [...messages, userMessage];

    setMessages(newHistory);
    setInput('');
    setLoading(true);
    setError(null);

    try {
      // Pass previous context (excluding welcome message if desired)
      const contextHistory = newHistory.slice(-6);
      const res = await api.sendChatMessage(userMessage.text, contextHistory);

      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: res.reply,
          is_demo: res.is_demo,
          demo_disclaimer: res.demo_disclaimer,
          api_error: res.api_error,
        },
      ]);
    } catch (err) {
      setError(err.message || 'An error occurred while generating a response.');
      setMessages((prev) => [
        ...prev,
        {
          sender: 'assistant',
          text: `⚠️ **Error:** ${err.message || 'Could not connect to the assistant.'}`,
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleClearChat = () => {
    setMessages([
      {
        sender: 'assistant',
        text: "Conversation cleared! What would you like to study next?",
        is_demo: false,
      },
    ]);
    setError(null);
  };

  return (
    <div className="chat-container">
      {/* Top action bar */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <div>
          <span style={{ fontSize: '0.85rem', color: '#64748b' }}>
            Session Chat • {messages.length} message{messages.length === 1 ? '' : 's'}
          </span>
        </div>
        <button className="btn-secondary" onClick={handleClearChat} title="Start a fresh conversation">
          <span>🔄</span> Clear Chat
        </button>
      </div>

      {error && (
        <div className="error-banner">
          <span>⚠️ {error}</span>
          <button className="btn-secondary" style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }} onClick={() => setError(null)}>
            Dismiss
          </button>
        </div>
      )}

      {/* Message List */}
      <div className="chat-messages-scroll">
        {messages.length === 1 && (
          <div className="chat-empty-state">
            <span className="empty-icon">📚</span>
            <h3 className="empty-title">Welcome to StudyMate AI!</h3>
            <p className="empty-desc">
              Your personalized academic mentor. Ask questions about algorithms, operating systems, networking, database concepts, or math proofs.
            </p>
            <SuggestedPrompts onSelectPrompt={(prompt) => handleSend(prompt)} />
          </div>
        )}

        {messages.map((msg, index) => (
          <div key={index} className={`chat-bubble-row ${msg.sender}`}>
            <div className={`avatar ${msg.sender === 'user' ? 'user-av' : 'assistant-av'}`}>
              {msg.sender === 'user' ? '👤' : '🎓'}
            </div>
            <div>
              <div className="bubble">
                <MarkdownText content={msg.text} />
              </div>

              {msg.is_demo && (
                <div style={{ fontSize: '0.75rem', color: '#d97706', marginTop: '0.3rem', display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                  <span>💡</span> {msg.demo_disclaimer || 'Simulated response (Demo Mode)'}
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="chat-bubble-row assistant">
            <div className="avatar assistant-av">🎓</div>
            <div className="bubble">
              <span className="typing-dots">
                <span className="typing-dot" />
                <span className="typing-dot" />
                <span className="typing-dot" />
              </span>
              <span style={{ fontSize: '0.82rem', color: '#64748b', marginLeft: '0.5rem' }}>
                StudyMate is thinking...
              </span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input bar */}
      <div className="chat-input-bar">
        <div className="chat-input-wrapper">
          <textarea
            className="chat-textarea"
            placeholder="Type your academic question here... (Press Enter to send, Shift+Enter for newline)"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={loading}
          />
        </div>
        <button
          className="btn-primary"
          onClick={() => handleSend()}
          disabled={!input.trim() || loading}
        >
          <span>Send</span>
          <span>➤</span>
        </button>
      </div>
    </div>
  );
}
