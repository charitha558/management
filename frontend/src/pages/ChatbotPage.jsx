import React, { useEffect, useRef, useState } from 'react';
import { Bot, Send, Sparkles } from 'lucide-react';
import { api } from '../services/api';

const QUICK_QUESTIONS = [
  'What is the current project status?',
  'Which materials are running low?',
  'What is the remaining project budget?',
  'How much cement is required?',
  'What are the possible reasons for project delays?',
  'Summarize my construction PDF.',
  'Give suggestions to improve project progress.',
];

export default function ChatbotPage() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      message:
        'Hello! I am the **Construction AI Assistant**. Ask me about project status, remaining budgets, low-stock materials, cement quantities, delay risks, or your uploaded construction PDFs.',
      source_mode: 'welcome',
      model_label: 'System Greeting',
    },
  ]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const endRef = useRef(null);

  useEffect(() => {
    api.getChatHistory('default-session')
      .then((rows) => {
        if (rows.length > 0) {
          setMessages((prev) => [
            prev[0],
            ...rows.map((r) => ({
              role: r.role,
              message: r.message,
              source_mode: r.source_mode,
              model_label:
                r.source_mode === 'gemini_ai'
                  ? 'Google Gemini AI'
                  : r.source_mode === 'demo_fallback'
                  ? 'Demo Fallback Response (DB-grounded)'
                  : '',
            })),
          ]);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const sendMessage = async (text) => {
    const trimmed = (text ?? input).trim();
    if (!trimmed || sending) return;

    setMessages((prev) => [...prev, { role: 'user', message: trimmed }]);
    setInput('');
    setSending(true);
    setError('');
    try {
      const res = await api.chat({ message: trimmed, session_id: 'default-session' });
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          message: res.reply,
          source_mode: res.source_mode,
          model_label: res.model_label,
          is_demo_response: res.is_demo_response,
        },
      ]);
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="card chat-shell">
      <div className="card-header" style={{ marginBottom: 10 }}>
        <div>
          <h3 className="card-title"><Bot size={20} color="#1d4ed8" /> Construction AI Assistant</h3>
          <p className="card-subtitle">Live database context enabled · Clearly distinguishes Gemini AI vs. Demo Fallback responses</p>
        </div>
        <span className="badge badge-blue"><Sparkles size={13} /> Intelligent Advisor</span>
      </div>

      {error && <div className="banner banner-danger" style={{ marginBottom: 10 }}>{error}</div>}

      <div className="chat-messages">
        {messages.map((m, idx) => (
          <div key={idx} className={`chat-bubble ${m.role}`}>
            <div>{m.message.replace(/\*\*/g, '')}</div>
            {m.role === 'assistant' && m.model_label && (
              <div className="chat-meta">
                <span className={`badge ${m.source_mode === 'gemini_ai' ? 'badge-green' : 'badge-amber'}`} style={{ fontSize: 10, padding: '2px 7px' }}>
                  {m.model_label}
                </span>
              </div>
            )}
          </div>
        ))}
        {sending && (
          <div className="chat-bubble assistant" style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span className="spinner dark" /> Thinking...
          </div>
        )}
        <div ref={endRef} />
      </div>

      <div className="chat-chips">
        {QUICK_QUESTIONS.map((q) => (
          <button key={q} type="button" className="chip" onClick={() => sendMessage(q)}>
            {q}
          </button>
        ))}
      </div>

      <form
        onSubmit={(e) => { e.preventDefault(); sendMessage(); }}
        style={{ display: 'flex', gap: 10 }}
      >
        <input
          className="form-input"
          placeholder="Ask Construction AI Assistant a question..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
        />
        <button type="submit" className="btn btn-primary" disabled={sending || !input.trim()}>
          <Send size={16} /> Send
        </button>
      </form>
    </div>
  );
}
