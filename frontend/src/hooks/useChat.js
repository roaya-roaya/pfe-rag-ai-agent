/**
 * useChat Hook — Chat state management and API communication.
 * 
 * Manages the complete chat lifecycle:
 * - Message list with localStorage persistence
 * - Sending messages through the AI Agent
 * - Loading states
 * - Error handling
 * - Conversation history for context
 */

import { useState, useCallback } from 'react';
import { useLocalStorage } from './useLocalStorage';
import { sendMessage } from '../api/client';

/**
 * Custom hook for chat functionality.
 * 
 * @returns {Object} Chat state and actions
 */
export function useChat() {
  // Persist messages in localStorage so they survive page refresh
  const [messages, setMessages, clearMessages] = useLocalStorage('rag-chat-messages', []);
  
  // Loading state while waiting for AI response
  const [isLoading, setIsLoading] = useState(false);
  
  // Error state
  const [error, setError] = useState(null);

  /**
   * Send a message and get an AI response.
   * 
   * @param {string} userMessage - The user's message text
   */
  const sendUserMessage = useCallback(async (userMessage) => {
    if (!userMessage.trim() || isLoading) return;

    // Clear any previous error
    setError(null);

    // Create the user message object
    const userMsg = {
      id: Date.now().toString(),
      role: 'user',
      content: userMessage.trim(),
      timestamp: new Date().toISOString(),
    };

    // Add user message to the list
    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    try {
      // Build conversation history for context (last 10 messages)
      const history = [...messages, userMsg]
        .slice(-10)
        .map(msg => ({ role: msg.role, content: msg.content }));

      // Send to backend AI Agent
      const response = await sendMessage(userMessage.trim(), history);

      // Create the AI response message
      const aiMsg = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.answer,
        sources: response.sources || [],
        workflow: response.workflow,
        route_reasoning: response.route_reasoning,
        timestamp: new Date().toISOString(),
      };

      // Add AI response to the list
      setMessages(prev => [...prev, aiMsg]);
    } catch (err) {
      console.error('Chat error:', err);
      
      const errorMessage = err.response?.data?.detail 
        || err.message 
        || 'Failed to get response. Please check if the backend is running.';
      
      setError(errorMessage);

      // Add error message as AI response
      const errorMsg = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: `⚠️ **Error:** ${errorMessage}`,
        sources: [],
        workflow: 'error',
        timestamp: new Date().toISOString(),
      };

      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  }, [messages, isLoading, setMessages]);

  /**
   * Start a new conversation (clear all messages).
   */
  const newChat = useCallback(() => {
    clearMessages();
    setError(null);
  }, [clearMessages]);

  return {
    messages,
    isLoading,
    error,
    sendUserMessage,
    newChat,
  };
}
