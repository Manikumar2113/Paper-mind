'use client';

import React, { useState } from 'react';
import { useAppStore } from '@/lib/store';
import { useDocuments } from '@/lib/hooks';
import ChatContainer from '@/components/chat/ChatContainer';
import DragDropZone from '@/components/upload/DragDropZone';
import EmptyState from '@/components/common/EmptyState';

export default function DashboardPage() {
  const { data: documents, isLoading } = useDocuments();
  const selectedDocumentId = useAppStore((state) => state.selectedDocumentId);

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin w-8 h-8 border-4 border-primary-200 border-t-primary-600 rounded-full" />
      </div>
    );
  }

  // No documents
  if (!documents || documents.length === 0) {
    return (
      <div className="p-8">
        <div className="max-w-2xl mx-auto">
          <h1 className="text-3xl font-bold text-slate-900 dark:text-white mb-8">
            Welcome to VectraMind
          </h1>
          <DragDropZone />
          <div className="mt-12">
            <h2 className="text-lg font-semibold text-slate-900 dark:text-white mb-4">
              How to get started:
            </h2>
            <ol className="space-y-2 text-slate-600 dark:text-slate-400">
              <li className="flex gap-3">
                <span className="font-semibold text-primary-600">1.</span>
                <span>Upload one or more PDF files</span>
              </li>
              <li className="flex gap-3">
                <span className="font-semibold text-primary-600">2.</span>
                <span>Ask any question about your documents</span>
              </li>
              <li className="flex gap-3">
                <span className="font-semibold text-primary-600">3.</span>
                <span>Get answers with sources and page citations</span>
              </li>
            </ol>
          </div>
        </div>
      </div>
    );
  }

  // Document selected
  if (selectedDocumentId) {
    return <ChatContainer key={selectedDocumentId} />;
  }

  // No document selected but documents exist
  return (
    <div className="flex items-center justify-center h-full">
      <EmptyState
        title="Select a Document"
        description="Choose a document from the sidebar to start chatting"
      />
    </div>
  );
}
