/**
 * LoadingDots — Animated typing indicator.
 * Three bouncing dots that show the AI is "thinking".
 */

import React from 'react';

export default function LoadingDots() {
  return (
    <div className="loading-dots" aria-label="AI is thinking">
      <span className="dot"></span>
      <span className="dot"></span>
      <span className="dot"></span>
    </div>
  );
}
