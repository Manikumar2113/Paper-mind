import axios, { AxiosInstance, AxiosError } from 'axios';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
});

// Error handler
export class APIError extends Error {
  constructor(
    public status: number,
    message: string,
    public details?: Record<string, any>
  ) {
    super(message);
    this.name = 'APIError';
  }
}

// Response interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    const status = error.response?.status || 500;
    const message = (error.response?.data as any)?.detail || error.message;
    throw new APIError(status, message, (error.response?.data as any)?.details);
  }
);

// Types
export interface Document {
  id: string;
  name: string;
  file_size: number;
  page_count: number;
  chunk_count: number;
  upload_timestamp: string;
  summary?: string;
  status: 'processing' | 'ready' | 'failed';
}

export interface SourceCitation {
  document_name: string;
  page_number: number;
  chunk_preview: string;
  relevance_score: number;
}

export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  sources?: SourceCitation[];
  timestamp: string;
}

export interface ChatSession {
  session_id: string;
  document_id: string;
  messages: ChatMessage[];
  created_at: string;
}

// API Methods
export const api = {
  // Upload
  uploadDocument: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await apiClient.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  },

  // Documents
  listDocuments: async () => {
    const response = await apiClient.get('/documents');
    return response.data as Document[];
  },

  getDocument: async (documentId: string) => {
    const response = await apiClient.get(`/documents/${documentId}`);
    return response.data as Document;
  },

  deleteDocument: async (documentId: string) => {
    await apiClient.delete(`/documents/${documentId}`);
  },

  // Chat
  sendChatMessage: async (
    query: string,
    documentId: string,
    sessionId?: string,
    includeSources: boolean = true
  ) => {
    const response = await apiClient.post('/chat/message', {
      query,
      document_id: documentId,
      session_id: sessionId,
      include_sources: includeSources,
    });
    
    return response.data as {
      message: string;
      sources: SourceCitation[];
      session_id: string;
      confidence: 'High' | 'Medium' | 'Low';
    };
  },

  listSessions: async () => {
    const response = await apiClient.get('/chat/sessions');
    return response.data;
  },

  getSession: async (sessionId: string) => {
    const response = await apiClient.get(`/chat/sessions/${sessionId}`);
    return response.data as ChatSession;
  },

  deleteSession: async (sessionId: string) => {
    await apiClient.delete(`/chat/sessions/${sessionId}`);
  },

  // Health
  checkHealth: async () => {
    try {
      const response = await apiClient.get('/health');
      return response.data;
    } catch (error) {
      return null;
    }
  },
};

export default apiClient;
