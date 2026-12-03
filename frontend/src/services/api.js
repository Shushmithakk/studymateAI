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

  const t0 = performance.now();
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

    // Timing for display: full round trip as the user feels it, and server-side processing time.
    if (data && typeof data === 'object' && !Array.isArray(data)) {
      data._elapsed_ms = Math.round(performance.now() - t0);
      const serverMs = Number(response.headers.get('X-Response-Time-ms'));
      if (!Number.isNaN(serverMs)) data._server_ms = serverMs;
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

  /**
   * Stream a chat reply. onText(chunk) is called as text arrives.
   * Resolves with { is_demo, first_token_ms, total_ms }; rejects on error events.
   */
  async streamChat(message, history, onText) {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 60000);
    const t0 = performance.now();
    let firstTokenMs = null;
    try {
      const response = await fetch(`${API_BASE_URL}/chat/stream`, {
        method: 'POST',
        signal: controller.signal,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message, history }),
      });
      if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.error || `Server responded with HTTP ${response.status}`);
      }
      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let buffer = '';
      let isDemo = false;
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const events = buffer.split('\n\n');
        buffer = events.pop();
        for (const raw of events) {
          if (!raw.startsWith('data: ')) continue;
          const evt = JSON.parse(raw.slice(6));
          if (evt.error) throw new Error(evt.error);
          if (evt.text) {
            if (firstTokenMs === null) firstTokenMs = Math.round(performance.now() - t0);
            onText(evt.text);
          }
          if (evt.done) isDemo = !!evt.is_demo;
        }
      }
      return { is_demo: isDemo, first_token_ms: firstTokenMs, total_ms: Math.round(performance.now() - t0) };
    } catch (error) {
      if (error.name === 'AbortError') throw new Error('The request timed out.');
      if (error.message.includes('Failed to fetch') || error.message.includes('NetworkError')) {
        throw new Error('Cannot connect to StudyMate backend. Make sure the Flask server is running on http://127.0.0.1:5000.');
      }
      throw error;
    } finally {
      clearTimeout(timeoutId);
    }
  },

  // ----- placement preparation -----
  async getAptitude(category = 'quant', count = 5) {
    return request(`/aptitude?category=${encodeURIComponent(category)}&count=${count}`, { method: 'GET' });
  },
  async getCodingProblems() {
    return request('/coding/problems', { method: 'GET' });
  },
  async getCodingProblem(id) {
    return request(`/coding/problems/${encodeURIComponent(id)}`, { method: 'GET' });
  },
  async runCode(problemId, code) {
    return request('/coding/run', { method: 'POST', body: JSON.stringify({ problem_id: problemId, code }) });
  },
  async getHint(problemId, level, code) {
    return request('/coding/hint', { method: 'POST', body: JSON.stringify({ problem_id: problemId, level, code }) });
  },
  async getInterviewQuestion(category = 'mixed', exclude = []) {
    const params = new URLSearchParams({ category });
    exclude.forEach((q) => params.append('exclude', q));
    return request(`/interview/question?${params.toString()}`, { method: 'GET' });
  },
  async evaluateAnswer(question, answer, category) {
    return request('/interview/evaluate', { method: 'POST', body: JSON.stringify({ question, answer, category }) });
  },
  async projectQuestions(title, description, tech) {
    return request('/project/questions', { method: 'POST', body: JSON.stringify({ title, description, tech }) });
  },
  async reviewResume(bullets, role) {
    return request('/resume/review', { method: 'POST', body: JSON.stringify({ bullets, role }) });
  },
};
