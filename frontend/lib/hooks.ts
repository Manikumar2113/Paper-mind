'use client';

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api, Document, ChatSession, SourceCitation, APIError } from '@/lib/api';
import { useCallback } from 'react';
import toast from 'react-hot-toast';

// ============ Document Hooks ============

export const useDocuments = () => {
  return useQuery({
    queryKey: ['documents'],
    queryFn: api.listDocuments,
    staleTime: 30000, // 30 seconds
    refetchInterval: 60000, // Refresh every minute
  });
};

export const useDocument = (documentId: string) => {
  return useQuery({
    queryKey: ['documents', documentId],
    queryFn: () => api.getDocument(documentId),
    enabled: !!documentId,
    staleTime: 30000,
  });
};

export const useUploadDocument = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (file: File) => api.uploadDocument(file),
    onSuccess: (data) => {
      toast.success(`Uploaded ${data.document_name}`);
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
    onError: (error: APIError) => {
      toast.error(`Upload failed: ${error.message}`);
    },
  });
};

export const useDeleteDocument = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (documentId: string) => api.deleteDocument(documentId),
    onSuccess: () => {
      toast.success('Document deleted');
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
    onError: (error: APIError) => {
      toast.error(`Delete failed: ${error.message}`);
    },
  });
};

// ============ Chat Hooks ============

export const useChatMessage = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      query,
      documentId,
      sessionId,
    }: {
      query: string;
      documentId: string;
      sessionId?: string;
    }) => api.sendChatMessage(query, documentId, sessionId),
    onSuccess: (data) => {
      // Invalidate sessions to get fresh data
      queryClient.invalidateQueries({ queryKey: ['sessions'] });
    },
    onError: (error: APIError) => {
      toast.error(`Error: ${error.message}`);
    },
  });
};

export const useChatSessions = () => {
  return useQuery({
    queryKey: ['sessions'],
    queryFn: api.listSessions,
    staleTime: 30000,
  });
};

export const useChatSession = (sessionId: string) => {
  return useQuery({
    queryKey: ['sessions', sessionId],
    queryFn: () => api.getSession(sessionId),
    enabled: !!sessionId,
    staleTime: 10000,
  });
};

export const useDeleteSession = () => {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) => api.deleteSession(sessionId),
    onSuccess: () => {
      toast.success('Session deleted');
      queryClient.invalidateQueries({ queryKey: ['sessions'] });
    },
    onError: (error: APIError) => {
      toast.error(`Delete failed: ${error.message}`);
    },
  });
};

// ============ Utility Hooks ============

export const useDebounce = <T,>(value: T, delay: number): T => {
  const [debouncedValue, setDebouncedValue] = React.useState<T>(value);

  React.useEffect(() => {
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    return () => clearTimeout(handler);
  }, [value, delay]);

  return debouncedValue;
};

// Re-export React for hooks
import * as React from 'react';
