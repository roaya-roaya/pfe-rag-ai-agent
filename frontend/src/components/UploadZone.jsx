/**
 * UploadZone — Drag & drop PDF upload component.
 * 
 * Features:
 * - Drag and drop support
 * - Click to browse
 * - File type validation (.pdf only)
 * - Upload progress bar
 * - Success/error feedback
 */

import React, { useState, useRef, useCallback } from 'react';
import { uploadPDF } from '../api/client';

export default function UploadZone({ onUploadSuccess }) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [statusText, setStatusText] = useState('');
  const fileInputRef = useRef(null);

  // Handle file upload
  const handleUpload = useCallback(async (file) => {
    if (!file) return;

    // Validate file type
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setStatusText('❌ Only PDF files are accepted');
      setTimeout(() => setStatusText(''), 3000);
      return;
    }

    setIsUploading(true);
    setProgress(0);
    setStatusText('Uploading...');

    try {
      const result = await uploadPDF(file, (percent) => {
        setProgress(percent);
        if (percent === 100) setStatusText('Processing & indexing...');
      });

      setStatusText(`✅ ${result.document.filename} indexed!`);
      if (onUploadSuccess) onUploadSuccess(result.document);

      // Clear status after delay
      setTimeout(() => {
        setStatusText('');
        setProgress(0);
      }, 3000);
    } catch (err) {
      const errorMsg = err.response?.data?.detail || 'Upload failed';
      setStatusText(`❌ ${errorMsg}`);
      setTimeout(() => setStatusText(''), 4000);
    } finally {
      setIsUploading(false);
    }
  }, [onUploadSuccess]);

  // Drag events
  const handleDragOver = (e) => { e.preventDefault(); setIsDragging(true); };
  const handleDragLeave = (e) => { e.preventDefault(); setIsDragging(false); };
  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    handleUpload(file);
  };

  // Click to browse
  const handleClick = () => {
    if (!isUploading) fileInputRef.current?.click();
  };
  const handleFileChange = (e) => {
    const file = e.target.files[0];
    handleUpload(file);
    e.target.value = ''; // Reset input
  };

  return (
    <div
      className={`upload-zone ${isDragging ? 'upload-zone--active' : ''}`}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      onClick={handleClick}
    >
      <input
        type="file"
        ref={fileInputRef}
        onChange={handleFileChange}
        accept=".pdf"
      />

      <div className="upload-zone-icon">📎</div>
      <div className="upload-zone-text">
        {isUploading ? 'Processing...' : 'Drop PDF here or click to browse'}
      </div>
      <div className="upload-zone-hint">PDF files only, max 50MB</div>

      {/* Progress bar */}
      {(isUploading || progress > 0) && (
        <div className="upload-progress">
          <div className="upload-progress-bar">
            <div
              className="upload-progress-fill"
              style={{ width: `${progress}%` }}
            />
          </div>
          {statusText && (
            <div className="upload-progress-text">{statusText}</div>
          )}
        </div>
      )}

      {/* Status text (when not uploading) */}
      {!isUploading && statusText && !progress && (
        <div className="upload-progress-text">{statusText}</div>
      )}
    </div>
  );
}
