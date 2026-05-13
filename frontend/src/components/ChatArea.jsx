/**
 * ChatArea — Main chat interface component.
 * 
 * Features:
 * - Message list with auto-scroll
 * - Welcome screen when no messages
 * - Chat input with textarea auto-resize
 * - Loading indicator while AI is thinking
 * - Header with status info and sidebar toggle
 */

import React, { useRef, useEffect, useState } from 'react';
import MessageBubble from './MessageBubble';
import LoadingDots from './LoadingDots';

export default function ChatArea({ messages, isLoading, onSendMessage, onToggleSidebar }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  }, [input]);

  // Send message handler
  const handleSend = () => {
    if (input.trim() && !isLoading) {
      onSendMessage(input.trim());
      setInput('');
    }
  };

  // Handle Enter key (Shift+Enter for newline)
  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const hasMessages = messages.length > 0;

  return (
    <div className="chat-area">
      {/* Header */}
      <header className="chat-header">
        <button className="btn-sidebar-toggle" onClick={onToggleSidebar} aria-label="Toggle sidebar">
          ☰
        </button>
        <h1 className="chat-header-title">RAG AI Agent</h1>
        <div className="chat-header-status">
          <span className="status-dot" />
          Online
        </div>
      </header>

      {/* Messages or Welcome */}
      <div className="messages-area">
        {hasMessages ? (
          <>
            {messages.map((msg) => (
              <MessageBubble key={msg.id} message={msg} />
            ))}
            {/* Loading indicator */}
            {isLoading && (
              <div className="message message--ai">
                <div className="message-avatar">🤖</div>
                <div className="message-content">
                  <div className="message-bubble">
                    <LoadingDots />
                  </div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </>
        ) : (
          <WelcomeScreen />
        )}
      </div>

      {/* Input Area */}
      <div className="chat-input-area">
        <div className="chat-input-wrapper">
          <textarea
            ref={textareaRef}
            className="chat-input"
            placeholder="Ask a question about your documents, or just chat..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
            disabled={isLoading}
            id="chat-input"
          />
          <button
            className="btn-send"
            onClick={handleSend}
            disabled={!input.trim() || isLoading}
            aria-label="Send message"
            id="btn-send"
          >
            ➤
          </button>
        </div>
        <p className="chat-input-hint">
          Press Enter to send • Shift+Enter for new line
        </p>
      </div>
    </div>
  );
}

/** Welcome screen shown when there are no messages */
function WelcomeScreen() {
  const features = [
    { icon: '📄', title: 'Upload PDFs', desc: 'Drag & drop your PDF documents to index them' },
    { icon: '🔍', title: 'Smart Search', desc: 'Ask questions and get answers from your documents' },
    { icon: '🤖', title: 'AI Agent', desc: 'Intelligent routing between RAG and general chat' },
    { icon: '📚', title: 'Source Citations', desc: 'Every answer includes document references' },
  ];

  return (
    <div className="welcome-screen">
      <div className="welcome-icon">🧠</div>
      <h2 className="welcome-title">RAG AI Agent</h2>
      <p className="welcome-subtitle">
        Upload your PDF documents and ask questions in natural language. 
        The AI agent will intelligently search your documents or provide general assistance.
      </p>
      <div className="welcome-features">
        {features.map((f, i) => (
          <div key={i} className="welcome-feature">
            <div className="welcome-feature-icon">{f.icon}</div>
            <div className="welcome-feature-title">{f.title}</div>
            <div className="welcome-feature-desc">{f.desc}</div>
          </div>
        ))}
      </div>
    </div>
  );
}
