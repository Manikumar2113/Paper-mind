'use client';

import React from 'react';
import { FileText, X } from 'lucide-react';

interface Source {
  document_name: string;
  page_number: number;
  chunk_preview: string;
  relevance_score: number;
}

interface SourcesPanelProps {
  sources?: Source[];
}

export default function SourcesPanel({ sources = [] }: SourcesPanelProps) {
  if (!sources || sources.length === 0) {
    return (
      <div className="p-6 h-full flex items-center justify-center">
        <div className="text-center">
          <FileText className="w-12 h-12 mx-auto mb-3 text-slate-300 dark:text-slate-600" />
          <p className="text-slate-600 dark:text-slate-400">
            Sources will appear here
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="p-6">
      <h3 className="text-lg font-bold text-slate-900 dark:text-white mb-4">
        Sources Used
      </h3>

      <div className="space-y-4">
        {sources.map((source, idx) => (
          <div
            key={idx}
            className="card p-4 border border-slate-200 dark:border-slate-700 hover:shadow-md transition-shadow"
          >
            {/* Document Info */}
            <div className="flex items-start gap-2 mb-2">
              <FileText className="w-4 h-4 text-primary-600 dark:text-primary-400 flex-shrink-0 mt-0.5" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-slate-900 dark:text-white truncate">
                  {source.document_name}
                </p>
                <p className="text-xs text-slate-600 dark:text-slate-400">
                  Page {source.page_number}
                </p>
              </div>
            </div>

            {/* Preview */}
            <p className="text-sm text-slate-700 dark:text-slate-300 mb-2 line-clamp-3">
              {source.chunk_preview}
            </p>

            {/* Score */}
            <div className="flex items-center justify-between pt-2 border-t border-slate-200 dark:border-slate-700">
              <span className="text-xs text-slate-600 dark:text-slate-400">
                Relevance
              </span>
              <div className="flex items-center gap-2">
                <div className="w-16 h-2 bg-slate-200 dark:bg-slate-700 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-primary-600 dark:bg-primary-400 transition-all"
                    style={{ width: `${source.relevance_score * 100}%` }}
                  />
                </div>
                <span className="text-xs font-semibold text-slate-700 dark:text-slate-300">
                  {Math.round(source.relevance_score * 100)}%
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
