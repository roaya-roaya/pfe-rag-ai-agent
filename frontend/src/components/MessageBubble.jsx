/**
 * MessageBubble — Renders a single chat message.
 * 
 * Features:
 * - User messages (right, gradient) vs AI messages (left, dark)
 * - Markdown rendering with react-markdown
 * - Code block support
 * - Source citations display
 * - Timestamp and workflow badge
 */

import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import SourceCard from './SourceCard';

export default function MessageBubble({ message }) {
  const isUser = message.role === 'user';
  const time = new Date(message.timestamp).toLocaleTimeString([], {
    hour: '2-digit',
    minute: '2-digit',
  });

  return (
    <div className={`message message--${isUser ? 'user' : 'ai'}`}>
      {/* Avatar */}
      <div className="message-avatar">
        {isUser ? '👤' : '🤖'}
      </div>

      {/* Content */}
      <div className="message-content">
        <div className="message-bubble">
          {isUser ? (
            // User messages: plain text
            <p>{message.content}</p>
          ) : (
            // AI messages: render Markdown
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.content}
            </ReactMarkdown>
          )}
        </div>

        {/* Sources (RAG responses only) */}
        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="sources-container">
            <div className="sources-title">📚 Sources used</div>
            <div className="sources-list">
              {message.sources.map((source, idx) => (
                <SourceCard key={idx} source={source} />
              ))}
            </div>
          </div>
        )}

        {/* Meta info */}
        <div className="message-meta">
          <span className="message-time">{time}</span>
          {!isUser && message.workflow && message.workflow !== 'error' && (
            <span className={`message-workflow message-workflow--${message.workflow}`}>
              {message.workflow === 'rag' ? '📄 RAG' : '💬 Chat'}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
