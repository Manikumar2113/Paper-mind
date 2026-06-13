'use client';

import { create } from 'zustand';

interface AppState {
  // Theme
  theme: 'light' | 'dark';
  setTheme: (theme: 'light' | 'dark') => void;

  // UI State
  sidebarOpen: boolean;
  setSidebarOpen: (open: boolean) => void;

  // Current Selection
  selectedDocumentId: string | null;
  setSelectedDocumentId: (id: string | null) => void;

  currentSessionId: string | null;
  setCurrentSessionId: (id: string | null) => void;

  // Loading States
  isLoadingChat: boolean;
  setIsLoadingChat: (loading: boolean) => void;

  isLoadingUpload: boolean;
  setIsLoadingUpload: (loading: boolean) => void;

  // Display
  showSources: boolean;
  setShowSources: (show: boolean) => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Theme
  theme: 'light',
  setTheme: (theme) => set({ theme }),

  // UI
  sidebarOpen: true,
  setSidebarOpen: (open) => set({ sidebarOpen: open }),

  // Selection
  selectedDocumentId: null,
  setSelectedDocumentId: (id) => set({ selectedDocumentId: id }),

  currentSessionId: null,
  setCurrentSessionId: (id) => set({ currentSessionId: id }),

  // Loading
  isLoadingChat: false,
  setIsLoadingChat: (loading) => set({ isLoadingChat: loading }),

  isLoadingUpload: false,
  setIsLoadingUpload: (loading) => set({ isLoadingUpload: loading }),

  // Display
  showSources: true,
  setShowSources: (show) => set({ showSources: show }),
}));
