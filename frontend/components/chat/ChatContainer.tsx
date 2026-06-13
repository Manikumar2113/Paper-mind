'use client';

import React, { useState, useRef, useEffect } from 'react';
import { useAppStore } from '@/lib/store';
import { useChatMessage, useChatSession } from '@/lib/hooks';
import ChatMessage from './ChatMessage';
import ChatInput from './ChatInput';
import SourcesPanel from './SourcesPanel';
import { ScrollArea } from '@/components/ui/ScrollArea';

export default function ChatContainer() {
  const selectedDocumentId = useAppStore((state) => state.selectedDocumentId);
  const currentSessionId = useAppStore((state) => state.currentSessionId);
  const setCurrentSessionId = useAppStore((state) => state.setCurrentSessionId);
  const showSources = useAppStore((state) => state.showSources);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const chatMutation = useChatMessage();
  const { data: session } = useChatSession(currentSessionId || '');
  const [messages, setMessages] = useState<any[]>([]);
  const [selectedSources, setSelectedSources] = useState<any[]>([]);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // Update messages when session changes
  useEffect(() => {
    if (session?.messages) {
      setMessages(session.messages);
    }
  }, [session]);

  const handleSendMessage = async (query: string) => {
    if (!selectedDocumentId) return;

    // Add user message
    const userMessage = {
      role: 'user',
      content: query,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);

    // Send to server
    try {
      const response = await chatMutation.mutateAsync({
        query,
        documentId: selectedDocumentId,
        sessionId: currentSessionId,
      });

      // Update session ID if new
      if (!currentSessionId) {
        setCurrentSessionId(response.session_id);
      }

      // Add assistant message
      const assistantMessage = {
        role: 'assistant',
        content: response.message,
        sources: response.sources,
        confidence: response.confidence,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
      setSelectedSources(response.sources);
    } catch (error) {
      // Error handled by mutation hook
    }
  };

  return (
    <div className="flex h-full">
      {/* Chat Area */}
      <div className={`flex-1 flex flex-col ${showSources ? 'lg:border-r lg:border-slate-200 lg:dark:border-slate-700' : ''}`}>
        {/* Messages */}
        <ScrollArea className="flex-1 p-6 space-y-4">
          {messages.length === 0 ? (
            <div className="flex items-center justify-center h-full">
              <div className="text-center">
                <h2 className="text-2xl font-bold text-slate-900 dark:text-white mb-2">
                  Start a conversation
                </h2>
                <p className="text-slate-600 dark:text-slate-400">
                  Ask questions about your document
                </p>
              </div>
            </div>
          ) : (
            messages.map((msg, idx) => (
              <ChatMessage
                key={idx}
                message={msg}
                onSourceClick={setSelectedSources}
              />
            ))
          )}
          <div ref={messagesEndRef} />
        </ScrollArea>

        {/* Input */}
        <div className="p-6 border-t border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800">
          <ChatInput
            onSendMessage={handleSendMessage}
            isLoading={chatMutation.isPending}
          />
        </div>
      </div>

      {/* Sources Panel */}
      {showSources && (
        <div className="hidden lg:block w-80 border-l border-slate-200 dark:border-slate-700 overflow-y-auto">
          <SourcesPanel sources={selectedSources} />
        </div>
      )}
    </div>
  );
}
