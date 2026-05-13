/**
 * Sidebar — Navigation sidebar with documents and upload.
 * 
 * Features:
 * - App logo and branding
 * - New Chat button
 * - List of uploaded/indexed documents with status
 * - Integrated upload zone
 * - Responsive toggle
 */

import React from 'react';
import UploadZone from './UploadZone';

export default function Sidebar({ documents, onNewChat, onUploadSuccess, isOpen, onClose }) {
  return (
    <>
      {/* Mobile overlay */}
      {isOpen && <div className="sidebar-overlay" onClick={onClose} />}

      <aside className={`sidebar ${isOpen ? 'sidebar--open' : ''}`}>
        {/* Header */}
        <div className="sidebar-header">
          <div className="sidebar-logo">
            <div className="sidebar-logo-icon">🧠</div>
            <span className="sidebar-logo-text">RAG Agent</span>
            <span className="sidebar-logo-badge">AI</span>
          </div>
          <button className="btn-new-chat" onClick={onNewChat} id="btn-new-chat">
            ✨ New Chat
          </button>
        </div>

        {/* Documents Section */}
        <div className="sidebar-section">
          <div className="sidebar-section-title">📁 Documents</div>
          
          {documents.length > 0 ? (
            <div className="document-list">
              {documents.map((doc, idx) => (
                <div key={idx} className="document-item">
                  <span className="document-icon">📄</span>
                  <div className="document-info">
                    <div className="document-name" title={doc.filename}>
                      {doc.filename}
                    </div>
                    <div className="document-meta">
                      {doc.chunks} chunks • {doc.pages?.length || '?'} pages
                    </div>
                  </div>
                  <div className="document-status" title="Indexed" />
                </div>
              ))}
            </div>
          ) : (
            <div className="no-documents">
              <div className="no-documents-icon">📭</div>
              <p>No documents yet</p>
              <p>Upload a PDF to get started</p>
            </div>
          )}
        </div>

        {/* Upload Zone */}
        <div className="sidebar-upload">
          <UploadZone onUploadSuccess={onUploadSuccess} />
        </div>
      </aside>
    </>
  );
}
