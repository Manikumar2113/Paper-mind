'use client';

import React, { useRef, useState } from 'react';
import { Upload, AlertCircle } from 'lucide-react';
import { useUploadDocument } from '@/lib/hooks';
import { useAppStore } from '@/lib/store';

export default function DragDropZone() {
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const uploadMutation = useUploadDocument();
  const setSelectedDocumentId = useAppStore((state) => state.setSelectedDocumentId);

  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDrop = async (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFiles(files);
    }
  };

  const handleFiles = async (files: FileList) => {
    // Process each file
    for (const file of Array.from(files)) {
      if (file.type !== 'application/pdf') {
        continue;
      }

      try {
        const result = await uploadMutation.mutateAsync(file);
        setSelectedDocumentId(result.document_id);
      } catch (error) {
        // Error handled by mutation
      }
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      handleFiles(e.target.files);
    }
  };

  return (
    <div>
      {/* Upload Area */}
      <div
        onDragEnter={handleDragEnter}
        onDragOver={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        onClick={() => fileInputRef.current?.click()}
        className={`border-2 border-dashed rounded-xl p-12 text-center cursor-pointer transition-all ${
          isDragging
            ? 'border-primary-500 bg-primary-50 dark:bg-primary-900 scale-105'
            : 'border-slate-300 dark:border-slate-600 bg-slate-50 dark:bg-slate-700 hover:border-primary-400 dark:hover:border-primary-500'
        }`}
      >
        <Upload className="w-12 h-12 mx-auto mb-4 text-primary-600 dark:text-primary-400" />
        <h3 className="text-lg font-semibold text-slate-900 dark:text-white mb-2">
          {isDragging ? 'Drop your PDF here' : 'Drop PDF files or click to upload'}
        </h3>
        <p className="text-slate-600 dark:text-slate-400 text-sm">
          Supports multiple PDF files up to 50MB each
        </p>
      </div>

      {/* Hidden Input */}
      <input
        ref={fileInputRef}
        type="file"
        accept=".pdf"
        multiple
        onChange={handleFileInput}
        className="hidden"
      />

      {/* Upload Progress */}
      {uploadMutation.isPending && (
        <div className="mt-4 p-4 bg-blue-50 dark:bg-blue-900 rounded-lg flex items-center gap-3">
          <div className="animate-spin w-4 h-4 border-2 border-blue-200 border-t-blue-600 rounded-full" />
          <span className="text-blue-700 dark:text-blue-200">Processing your PDF...</span>
        </div>
      )}

      {/* Error Display */}
      {uploadMutation.isError && (
        <div className="mt-4 p-4 bg-red-50 dark:bg-red-900 rounded-lg flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-red-600 dark:text-red-400" />
          <div>
            <p className="text-red-700 dark:text-red-200 font-medium">Upload failed</p>
            <p className="text-red-600 dark:text-red-300 text-sm">
              {uploadMutation.error?.message}
            </p>
          </div>
        </div>
      )}

      {/* Success Display */}
      {uploadMutation.isSuccess && (
        <div className="mt-4 p-4 bg-green-50 dark:bg-green-900 rounded-lg">
          <p className="text-green-700 dark:text-green-200">
            ✓ {uploadMutation.data?.document_name} uploaded successfully
          </p>
          {uploadMutation.data?.summary && (
            <p className="text-green-600 dark:text-green-300 text-sm mt-2">
              Summary: {uploadMutation.data.summary.substring(0, 100)}...
            </p>
          )}
        </div>
      )}
    </div>
  );
}
