'use client';

import React from 'react';
import { Plus, Trash2, FileText, Loader } from 'lucide-react';
import { useAppStore } from '@/lib/store';
import { useDocuments, useDeleteDocument } from '@/lib/hooks';
import { format } from 'date-fns';

export default function Sidebar() {
  const sidebarOpen = useAppStore((state) => state.sidebarOpen);
  const selectedDocumentId = useAppStore((state) => state.selectedDocumentId);
  const setSelectedDocumentId = useAppStore((state) => state.setSelectedDocumentId);
  const setCurrentSessionId = useAppStore((state) => state.setCurrentSessionId);

  const { data: documents } = useDocuments();
  const deleteDocument = useDeleteDocument();

  if (!sidebarOpen) return null;

  return (
    <aside className="w-64 bg-white dark:bg-slate-800 border-r border-slate-200 dark:border-slate-700 overflow-y-auto">
      {/* New Chat Button */}
      <div className="p-4 border-b border-slate-200 dark:border-slate-700">
        <button className="w-full btn-primary flex items-center justify-center gap-2">
          <Plus className="w-4 h-4" />
          New Chat
        </button>
      </div>

      {/* Documents */}
      <div className="p-4">
        <h3 className="text-xs uppercase font-semibold text-slate-500 dark:text-slate-400 mb-3">
          Documents
        </h3>

        {!documents || documents.length === 0 ? (
          <p className="text-sm text-slate-500 dark:text-slate-400">
            No documents uploaded yet
          </p>
        ) : (
          <div className="space-y-2">
            {documents.map((doc) => (
              <div
                key={doc.id}
                onClick={() => {
                  setSelectedDocumentId(doc.id);
                  setCurrentSessionId(null);
                }}
                className={`p-3 rounded-lg cursor-pointer transition-colors group ${
                  selectedDocumentId === doc.id
                    ? 'bg-primary-100 dark:bg-primary-900'
                    : 'hover:bg-slate-100 dark:hover:bg-slate-700'
                }`}
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start gap-2 flex-1 min-w-0">
                    <FileText className="w-4 h-4 text-primary-600 dark:text-primary-400 flex-shrink-0 mt-0.5" />
                    <div className="min-w-0">
                      <p className="text-sm font-medium text-slate-900 dark:text-white truncate">
                        {doc.name}
                      </p>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1">
                        {doc.page_count} pages • {doc.chunk_count} chunks
                      </p>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                        {format(new Date(doc.upload_timestamp), 'MMM d')}
                      </p>
                    </div>
                  </div>

                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      deleteDocument.mutate(doc.id);
                    }}
                    disabled={deleteDocument.isPending}
                    className="p-1 rounded hover:bg-red-100 dark:hover:bg-red-900 transition-colors opacity-0 group-hover:opacity-100 flex-shrink-0"
                  >
                    {deleteDocument.isPending ? (
                      <Loader className="w-4 h-4 animate-spin text-red-600" />
                    ) : (
                      <Trash2 className="w-4 h-4 text-red-600" />
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </aside>
  );
}
