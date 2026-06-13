'use client';

import React from 'react';
import { User, Bot, Copy, Check } from 'lucide-react';
import { format } from 'date-fns';
import ReactMarkdown from 'react-markdown';
import { useState } from 'react';
import toast from 'react-hot-toast';

interface ChatMessageProps {
  message: {
    role: 'user' | 'assistant';
    content: string;
    sources?: any[];
    confidence?: string;
    timestamp: string;
  };
  onSourceClick?: (sources: any[]) => void;
}

export default function ChatMessage({ message, onSourceClick }: ChatMessageProps) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';

  const handleCopy = () => {
    navigator.clipboard.writeText(message.content);
    setCopied(true);
    toast.success('Copied to clipboard');
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className={`flex gap-4 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {!isUser && (
        <Bot className="w-6 h-6 text-primary-600 dark:text-primary-400 flex-shrink-0 mt-1" />
      )}

      <div className={`max-w-2xl ${isUser ? 'order-2' : 'order-1'}`}>
        <div
          className={`rounded-lg p-4 ${
            isUser
              ? 'bg-primary-100 dark:bg-primary-900'
              : 'bg-slate-100 dark:bg-slate-800'
          }`}
        >
          {/* Message Content */}
          <div className="prose dark:prose-invert max-w-none prose-sm">
            {isUser ? (
              <p className="text-slate-900 dark:text-white">{message.content}</p>
            ) : (
              <ReactMarkdown
                components={{
                  p: ({ node, ...props }) => (
                    <p className="text-slate-900 dark:text-white" {...props} />
                  ),
                  a: ({ node, ...props }) => (
                    <a className="text-primary-600 dark:text-primary-400 hover:underline" {...props} />
                  ),
                  code: ({ node, inline, ...props }: any) =>
                    inline ? (
                      <code className="bg-slate-200 dark:bg-slate-700 px-1 rounded text-sm" {...props} />
                    ) : (
                      <code className="block bg-slate-200 dark:bg-slate-700 p-2 rounded text-sm overflow-x-auto" {...props} />
                    ),
                }}
              >
                {message.content}
              </ReactMarkdown>
            )}
          </div>

          {/* Sources and Confidence */}
          {!isUser && (
            <div className="flex items-center gap-4 mt-3 pt-3 border-t border-slate-200 dark:border-slate-700 text-xs">
              {message.confidence && (
                <span className="text-slate-600 dark:text-slate-400">
                  Confidence: <span className="font-semibold">{message.confidence}</span>
                </span>
              )}

              {message.sources && message.sources.length > 0 && (
                <button
                  onClick={() => onSourceClick?.(message.sources)}
                  className="text-primary-600 dark:text-primary-400 hover:underline"
                >
                  {message.sources.length} source{message.sources.length !== 1 ? 's' : ''}
                </button>
              )}
            </div>
          )}
        </div>

        {/* Timestamp and Actions */}
        <div className="flex items-center gap-2 mt-2 text-xs text-slate-500 dark:text-slate-400">
          <span>{format(new Date(message.timestamp), 'HH:mm')}</span>
          {!isUser && (
            <button
              onClick={handleCopy}
              className="p-1 rounded hover:bg-slate-200 dark:hover:bg-slate-700 transition-colors"
            >
              {copied ? (
                <Check className="w-3 h-3 text-green-600" />
              ) : (
                <Copy className="w-3 h-3" />
              )}
            </button>
          )}
        </div>
      </div>

      {isUser && (
        <User className="w-6 h-6 text-slate-400 dark:text-slate-500 flex-shrink-0 mt-1 order-1" />
      )}
    </div>
  );
}
