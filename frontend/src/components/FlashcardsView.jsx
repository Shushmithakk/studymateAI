import React, { useState } from 'react';
import { api } from '../services/api';

export default function FlashcardsView() {
  const [topicOrNotes, setTopicOrNotes] = useState('');
  const [count, setCount] = useState(5);
  const [cardsData, setCardsData] = useState(null);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerateCards = async (e) => {
    e?.preventDefault();
    if (!topicOrNotes.trim() || loading) return;

    setLoading(true);
    setError(null);
    setCardsData(null);
    setCurrentIndex(0);
    setIsFlipped(false);

    try {
      const data = await api.generateFlashcards(topicOrNotes.trim(), count);
      setCardsData(data);
    } catch (err) {
      setError(err.message || 'Failed to generate flashcards.');
    } finally {
      setLoading(false);
    }
  };

  const handleFlip = () => {
    setIsFlipped(!isFlipped);
  };

  const handleNext = () => {
    if (!cardsData?.cards) return;
    setIsFlipped(false);
    setCurrentIndex((prev) => (prev + 1) % cardsData.cards.length);
  };

  const handlePrev = () => {
    if (!cardsData?.cards) return;
    setIsFlipped(false);
    setCurrentIndex((prev) => (prev - 1 + cardsData.cards.length) % cardsData.cards.length);
  };

  const sampleCardTopics = ['Database Normalization & Keys', 'Data Structures & Algorithms', 'Network Security Fundamentals'];

  const currentCard = cardsData?.cards?.[currentIndex];
  const totalCards = cardsData?.cards?.length || 0;

  return (
    <div style={{ maxWidth: '850px', width: '100%', margin: '0 auto' }}>
      <div className="tool-card">
        <h3 style={{ fontSize: '1.2rem', marginBottom: '0.4rem', color: '#1e293b' }}>
          🗂️ Study Flashcard Generator
        </h3>
        <p style={{ fontSize: '0.88rem', color: '#64748b', marginBottom: '1.25rem' }}>
          Generate active-recall flashcards from any topic, book chapter, or revision notes. Click each card to reveal the answer!
        </p>

        <form onSubmit={handleGenerateCards}>
          <div style={{ display: 'grid', gridTemplateColumns: '3fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div>
              <label className="form-label">Subject, Topic, or Revision Concept</label>
              <input
                type="text"
                className="form-input"
                placeholder="e.g., Database Normalization, Computer Architecture..."
                value={topicOrNotes}
                onChange={(e) => setTopicOrNotes(e.target.value)}
                disabled={loading}
              />
            </div>

            <div>
              <label className="form-label">Card Count</label>
              <select
                className="form-select"
                value={count}
                onChange={(e) => setCount(Number(e.target.value))}
                disabled={loading}
              >
                <option value={3}>3 Cards</option>
                <option value={5}>5 Cards</option>
                <option value={7}>7 Cards</option>
              </select>
            </div>
          </div>

          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '0.75rem' }}>
            <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
              <span style={{ fontSize: '0.78rem', color: '#64748b' }}>Quick picks:</span>
              {sampleCardTopics.map((t) => (
                <button
                  type="button"
                  key={t}
                  className="btn-secondary"
                  style={{ padding: '0.2rem 0.5rem', fontSize: '0.75rem' }}
                  onClick={() => setTopicOrNotes(t)}
                >
                  {t}
                </button>
              ))}
            </div>

            <button type="submit" className="btn-primary" disabled={!topicOrNotes.trim() || loading}>
              {loading ? (
                <>
                  <span className="typing-dots">
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                    <span className="typing-dot" />
                  </span>
                  <span>Generating Cards...</span>
                </>
              ) : (
                <>
                  <span>Create Flashcards</span>
                  <span>🗂️</span>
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

      {cardsData && currentCard && (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, color: '#64748b' }}>
              Card {currentIndex + 1} of {totalCards}
            </span>
            {cardsData.is_demo && (
              <span className="mode-badge demo" title="Simulated demo output">
                💡 Demo Mode
              </span>
            )}
          </div>

          {cardsData.is_demo && cardsData.demo_disclaimer && (
            <div className="demo-banner">
              <span>ℹ️</span> {cardsData.demo_disclaimer}
            </div>
          )}

          {/* Interactive Card */}
          <div className="flashcard-stage">
            <div
              className="flashcard-container"
              onClick={handleFlip}
              style={{
                backgroundColor: isFlipped ? '#f0fdf4' : '#ffffff',
                borderColor: isFlipped ? '#86efac' : '#cbd5e1',
              }}
            >
              <span className="flashcard-tag" style={{ color: isFlipped ? '#15803d' : '#2563eb' }}>
                {isFlipped ? 'Answer / Explanation (Back)' : 'Question / Concept (Front)'}
              </span>

              <p className="flashcard-text">
                {isFlipped ? currentCard.back : currentCard.front}
              </p>

              <span className="flashcard-hint">
                🔄 Click anywhere on the card to {isFlipped ? 'show question' : 'reveal answer'}
              </span>
            </div>

            {/* Navigation Controls */}
            <div className="flashcard-controls">
              <button className="btn-secondary" onClick={handlePrev}>
                ◀ Previous Card
              </button>

              <button className="btn-secondary" onClick={handleFlip}>
                🔄 Flip Card
              </button>

              <button className="btn-primary" onClick={handleNext}>
                Next Card ▶
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
