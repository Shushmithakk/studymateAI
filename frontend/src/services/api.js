/**
 * StudyMate AI - Frontend API Service
 * Encapsulates all HTTP calls to the Flask backend.
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:5000/api';

async function request(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;
  
  // Set up 30-second timeout controller
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 30000);

  const defaultHeaders = {
    'Content-Type': 'application/json',
  };

  try {
    const response = await fetch(url, {
      ...options,
      signal: controller.signal,
      headers: {
        ...defaultHeaders,
        ...options.headers,
      },
    });
    clearTimeout(timeoutId);

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      const errorMessage = data.error || `Server responded with HTTP ${response.status}`;
      throw new Error(errorMessage);
    }

    return data;
  } catch (error) {
    clearTimeout(timeoutId);
    if (error.name === 'AbortError') {
      throw new Error('The request timed out. Please check if the backend server is responding.');
    }
    if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
      throw new Error(
        'Cannot connect to StudyMate backend. Make sure the Flask server is running on http://127.0.0.1:5000.'
      );
    }
    throw error;
  }
}

export const api = {
  /**
   * Health check to detect backend server and AI mode
   */
  async getHealth() {
    return request('/health', { method: 'GET' });
  },

  /**
   * Validate and set Gemini API key dynamically
   */
  async configureApiKey(apiKey) {
    return request('/config/key', {
      method: 'POST',
      body: JSON.stringify({ api_key: apiKey }),
    });
  },

  /**
   * Send a chat message with recent conversation history
   */
  async sendChatMessage(message, history = []) {
    return request('/chat', {
      method: 'POST',
      body: JSON.stringify({ message, history }),
    });
  },

  /**
   * Request a structured concept explanation
   */
  async explainConcept(topic, level = 'beginner') {
    return request('/explain', {
      method: 'POST',
      body: JSON.stringify({ topic, level }),
    });
  },

  /**
   * Summarize student study notes
   */
  async summarizeNotes(notes) {
    return request('/summarize', {
      method: 'POST',
      body: JSON.stringify({ notes }),
    });
  },

  /**
   * Generate multiple-choice quiz questions
   */
  async generateQuiz(topic, count = 4) {
    return request('/quiz', {
      method: 'POST',
      body: JSON.stringify({ topic, count }),
    });
  },

  /**
   * Generate study flashcards
   */
  async generateFlashcards(topicOrNotes, count = 5) {
    return request('/flashcards', {
      method: 'POST',
      body: JSON.stringify({ topic_or_notes: topicOrNotes, count }),
    });
  },
};
