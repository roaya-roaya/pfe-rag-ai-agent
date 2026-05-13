/**
 * App.jsx — Root component for the RAG AI Agent frontend.
 * 
 * Orchestrates:
 * - Sidebar (documents, upload, new chat)
 * - Chat area (messages, input)
 * - State management (documents, sidebar visibility)
 * - Health check on mount to load existing documents
 */

import React, { useState, useEffect, useCallback } from 'react';
import Sidebar from './components/Sidebar';
import ChatArea from './components/ChatArea';
import { useChat } from './hooks/useChat';
import { checkHealth } from './api/client';

export default function App() {
  // Chat state from custom hook
  const { messages, isLoading, sendUserMessage, newChat } = useChat();

  // Documents indexed in the backend
  const [documents, setDocuments] = useState([]);

  // Sidebar visibility (for mobile responsive)
  const [sidebarOpen, setSidebarOpen] = useState(false);

  // Load existing documents on mount
  useEffect(() => {
    async function loadDocuments() {
      try {
        const health = await checkHealth();
        if (health.documents_list) {
          setDocuments(health.documents_list);
        }
      } catch (err) {
        console.warn('Backend not available:', err.message);
      }
    }
    loadDocuments();
  }, []);

  // Handle successful PDF upload
  const handleUploadSuccess = useCallback((docInfo) => {
    setDocuments(prev => {
      // Avoid duplicates
      const exists = prev.some(d => d.filename === docInfo.filename);
      if (exists) return prev;
      return [...prev, docInfo];
    });
  }, []);

  // Handle new chat
  const handleNewChat = useCallback(() => {
    newChat();
    setSidebarOpen(false);
  }, [newChat]);

  return (
    <div className="app-layout">
      <Sidebar
        documents={documents}
        onNewChat={handleNewChat}
        onUploadSuccess={handleUploadSuccess}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />
      <ChatArea
        messages={messages}
        isLoading={isLoading}
        onSendMessage={sendUserMessage}
        onToggleSidebar={() => setSidebarOpen(prev => !prev)}
      />
    </div>
  );
}
