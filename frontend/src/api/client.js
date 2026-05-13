/**
 * API Client — Axios instance and API functions.
 * 
 * Centralized HTTP client for communicating with the FastAPI backend.
 * All API calls go through this module for consistent error handling.
 */

import axios from 'axios';

// Base URL for the FastAPI backend
const API_BASE_URL = 'http://localhost:8000';

// Create a configured Axios instance
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 2 minutes (LLM responses can take time)
  headers: {
    'Content-Type': 'application/json',
  },
});

/**
 * Send a chat message to the AI Agent.
 * 
 * The agent will automatically decide between RAG and general chat.
 * 
 * @param {string} message - The user's message
 * @param {Array} conversationHistory - Previous messages [{role, content}]
 * @returns {Object} { answer, sources, workflow, route_reasoning }
 */
export async function sendMessage(message, conversationHistory = []) {
  const response = await apiClient.post('/chat', {
    message,
    conversation_history: conversationHistory.map(msg => ({
      role: msg.role,
      content: msg.content,
    })),
  });
  return response.data;
}

/**
 * Upload a PDF file for processing and indexing.
 * 
 * @param {File} file - The PDF file to upload
 * @param {Function} onProgress - Progress callback (0-100)
 * @returns {Object} { status, message, document }
 */
export async function uploadPDF(file, onProgress = () => {}) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post('/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    timeout: 300000, // 5 minutes for large PDFs
    onUploadProgress: (progressEvent) => {
      const percent = Math.round(
        (progressEvent.loaded * 100) / (progressEvent.total || 1)
      );
      onProgress(percent);
    },
  });
  return response.data;
}

/**
 * Check the health status of the backend API.
 * 
 * @returns {Object} { status, documents, total_chunks, documents_list }
 */
export async function checkHealth() {
  const response = await apiClient.get('/health');
  return response.data;
}

export default apiClient;
