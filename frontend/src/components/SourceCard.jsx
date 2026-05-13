/**
 * SourceCard — Displays a document source citation.
 * Shows filename, page number, relevance score, and a text preview.
 */

import React from 'react';

export default function SourceCard({ source }) {
  // Calculate a human-readable relevance score (lower distance = higher relevance)
  const relevance = source.score < 0.5 ? 'High' : source.score < 1.0 ? 'Medium' : 'Low';

  return (
    <div className="source-card">
      <div className="source-card-header">
        <span className="source-card-filename">
          📄 {source.filename}
          <span className="source-card-page">Page {source.page}</span>
        </span>
        <span className="source-card-score">
          {relevance} relevance
        </span>
      </div>
      {source.chunk_preview && (
        <p className="source-card-preview">{source.chunk_preview}</p>
      )}
    </div>
  );
}
