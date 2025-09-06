import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Create axios instance with base configuration
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.status, error.response?.data);
    return Promise.reject(error);
  }
);

// Workflow API functions
export const workflowAPI = {
  // Create a new workflow
  createWorkflow: async (workflowData) => {
    const response = await api.post('/workflow/', workflowData);
    return response.data;
  },

  // Get all workflows
  getWorkflows: async (skip = 0, limit = 100) => {
    const response = await api.get(`/workflow/?skip=${skip}&limit=${limit}`);
    return response.data;
  },

  // Get workflow by ID
  getWorkflow: async (workflowId) => {
    const response = await api.get(`/workflow/${workflowId}`);
    return response.data;
  },

  // Update workflow
  updateWorkflow: async (workflowId, updateData) => {
    const response = await api.put(`/workflow/${workflowId}`, updateData);
    return response.data;
  },

  // Delete workflow
  deleteWorkflow: async (workflowId) => {
    await api.delete(`/workflow/${workflowId}`);
  },

  // Validate workflow
  validateWorkflow: async (workflowDefinition) => {
    const response = await api.post('/workflow/validate', workflowDefinition);
    return response.data;
  },

  // Execute workflow
  executeWorkflow: async (workflowId, query, sessionId = null) => {
    const response = await api.post('/workflow/execute', {
      workflow_id: workflowId,
      query,
      session_id: sessionId,
    });
    return response.data;
  },

  // Get component schemas
  getComponentSchemas: async () => {
    const response = await api.get('/workflow/components/schemas');
    return response.data;
  },
};

// Documents API functions
export const documentsAPI = {
  // Upload document
  uploadDocument: async (file, workflowId) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('workflow_id', workflowId);

    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  // Get documents
  getDocuments: async (workflowId = null, skip = 0, limit = 100) => {
    const params = new URLSearchParams({ skip, limit });
    if (workflowId) params.append('workflow_id', workflowId);

    const response = await api.get(`/documents/?${params}`);
    return response.data;
  },

  // Get document by ID
  getDocument: async (documentId) => {
    const response = await api.get(`/documents/${documentId}`);
    return response.data;
  },

  // Delete document
  deleteDocument: async (documentId) => {
    await api.delete(`/documents/${documentId}`);
  },
};

// Chat API functions
export const chatAPI = {
  // Send chat query
  sendQuery: async (workflowId, query, sessionId = null) => {
    const response = await api.post('/chat/query', {
      workflow_id: workflowId,
      query,
      session_id: sessionId,
    });
    return response.data;
  },

  // Get chat history
  getChatHistory: async (sessionId) => {
    const response = await api.get(`/chat/history/${sessionId}`);
    return response.data;
  },

  // Get chat sessions
  getChatSessions: async (workflowId = null, skip = 0, limit = 100) => {
    const params = new URLSearchParams({ skip, limit });
    if (workflowId) params.append('workflow_id', workflowId);

    const response = await api.get(`/chat/sessions?${params}`);
    return response.data;
  },

  // Delete chat session
  deleteChatSession: async (sessionId) => {
    await api.delete(`/chat/sessions/${sessionId}`);
  },
};

export default api;