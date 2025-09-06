// Component Types
export const COMPONENT_TYPES = {
  USER_QUERY: 'user_query',
  KNOWLEDGE_BASE: 'knowledge_base',
  LLM_ENGINE: 'llm_engine',
  WEB_SEARCH: 'web_search',
  OUTPUT: 'output',
};

// Node Types for React Flow
export const NODE_TYPES = {
  userQuery: 'user_query',
  knowledgeBase: 'knowledge_base',
  llmEngine: 'llm_engine',
  webSearch: 'web_search',
  output: 'output',
};

// Component Metadata
export const COMPONENT_METADATA = {
  [COMPONENT_TYPES.USER_QUERY]: {
    label: 'User Query',
    description: 'Entry point for user questions and queries',
    color: 'bg-blue-500',
    icon: '💬',
    maxInputs: 0,
    maxOutputs: 1,
  },
  [COMPONENT_TYPES.KNOWLEDGE_BASE]: {
    label: 'Knowledge Base',
    description: 'Document processing and semantic search',
    color: 'bg-green-500',
    icon: '📚',
    maxInputs: 1,
    maxOutputs: 1,
  },
  [COMPONENT_TYPES.LLM_ENGINE]: {
    label: 'LLM Engine',
    description: 'AI language model processing',
    color: 'bg-purple-500',
    icon: '🤖',
    maxInputs: 2,
    maxOutputs: 1,
  },
  [COMPONENT_TYPES.WEB_SEARCH]: {
    label: 'Web Search',
    description: 'Search the web for information',
    color: 'bg-orange-500',
    icon: '🌐',
    maxInputs: 1,
    maxOutputs: 1,
  },
  [COMPONENT_TYPES.OUTPUT]: {
    label: 'Output',
    description: 'Final response display and formatting',
    color: 'bg-red-500',
    icon: '📤',
    maxInputs: 1,
    maxOutputs: 0,
  },
};

// Default node configurations
export const DEFAULT_NODE_CONFIG = {
  [COMPONENT_TYPES.USER_QUERY]: {
    placeholder_text: 'Enter your question...',
    max_length: 1000,
  },
  [COMPONENT_TYPES.KNOWLEDGE_BASE]: {
    max_documents: 10,
    chunk_size: 1000,
    chunk_overlap: 200,
    similarity_threshold: 0.7,
    max_results: 5,
    embedding_model: 'text-embedding-3-small',
  },
  [COMPONENT_TYPES.LLM_ENGINE]: {
    model: 'gpt-3.5-turbo',
    temperature: 0.7,
    max_tokens: 1000,
    prompt: 'You are a helpful assistant.',
  },
  [COMPONENT_TYPES.WEB_SEARCH]: {
    max_results: 5,
  },
  [COMPONENT_TYPES.OUTPUT]: {
    format: 'text',
    show_sources: true,
  },
};

// Edge Types
export const EDGE_TYPES = {
  default: 'default',
  step: 'step',
  smoothstep: 'smoothstep',
};

// Workflow States
export const WORKFLOW_STATES = {
  DRAFT: 'draft',
  ACTIVE: 'active',
  ARCHIVED: 'archived',
};

// Message Types
export const MESSAGE_TYPES = {
  USER: 'user',
  ASSISTANT: 'assistant',
  SYSTEM: 'system',
};

// File Types
export const ALLOWED_FILE_TYPES = {
  PDF: '.pdf',
  TXT: '.txt',
  MD: '.md',
};

// UI Constants
export const UI_CONSTANTS = {
  SIDEBAR_WIDTH: 280,
  CONFIG_PANEL_WIDTH: 320,
  MIN_NODE_DISTANCE: 150,
  GRID_SIZE: 20,
  ZOOM_LEVELS: {
    MIN: 0.1,
    MAX: 2.0,
    STEP: 0.1,
  },
};

// Toast Messages
export const TOAST_MESSAGES = {
  WORKFLOW_SAVED: 'Workflow saved successfully',
  WORKFLOW_DELETED: 'Workflow deleted successfully',
  WORKFLOW_EXECUTED: 'Workflow executed successfully',
  DOCUMENT_UPLOADED: 'Document uploaded successfully',
  DOCUMENT_DELETED: 'Document deleted successfully',
  ERROR_OCCURRED: 'An error occurred',
  VALIDATION_FAILED: 'Workflow validation failed',
  CONNECTION_ERROR: 'Connection error',
};

// Local Storage Keys
export const STORAGE_KEYS = {
  CURRENT_WORKFLOW: 'current_workflow',
  USER_PREFERENCES: 'user_preferences',
  RECENT_SESSIONS: 'recent_sessions',
};